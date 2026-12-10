"""The model client pins the provider and refuses silent setting changes (W2).

No live model is called: LiteLLM's ``acompletion`` is replaced by a fake that
behaves like OpenRouter, including the logger events LiteLLM emits.

    uv run pytest tests/test_model_client.py -v
"""

import asyncio
import json

import litellm
import pytest

import harbor.llms.lite_llm as harbor_lite_llm
from tagent.models import client as model_client
from tagent.models.client import (
    MalformedReply,
    ModelCallError,
    ModelClient,
    ModelSettings,
    SettingNotApplied,
    parse_json_reply,
    served_matches,
)

SETTINGS = ModelSettings(
    model_id="openrouter/openai/gpt-oss-120b",
    quantizations=("bf16", "fp16", "fp8"),
    temperature=0.0,
    reasoning_effort="low",
)
PINNED = ModelSettings(model_id="openrouter/openai/gpt-oss-120b", provider="deepinfra", temperature=0.0)


def fake_acompletion(served="DeepInfra", drop=(), content='{"classification": "conceptual_hint"}'):
    """An acompletion stand-in. ``drop`` removes keys from the body it reports as sent."""

    async def _fake(**kwargs):
        body = {
            "model": kwargs["model"].removeprefix("openrouter/"),
            "messages": kwargs["messages"],
            "temperature": kwargs.get("temperature"),
            "reasoning_effort": kwargs.get("reasoning_effort"),
            "response_format": kwargs.get("response_format"),
            **(kwargs.get("extra_body") or {}),
        }
        for key in drop:
            body.pop(key, None)
        logger_fn = kwargs.get("logger_fn")
        if logger_fn:
            logger_fn({"log_event_type": "pre_api_call", "additional_args": {"complete_input_dict": body}})
        raw = {
            "id": "gen-123",
            "provider": served,
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 20,
                "completion_tokens_details": {"reasoning_tokens": 7},
                "cost": 0.00042,
            },
        }
        if logger_fn:
            logger_fn({"log_event_type": "post_api_call", "original_response": json.dumps(raw)})
        return litellm.ModelResponse(
            id="gen-123",
            choices=[{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
            usage={"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
        )

    return _fake


@pytest.fixture
def client(tmp_path, monkeypatch):
    original = ModelClient._llm

    def _llm(self):
        llm = original(self)
        llm._supports_response_format = True
        return llm

    monkeypatch.setattr(ModelClient, "_llm", _llm)
    return ModelClient(SETTINGS, tmp_path)


def run(coroutine):
    return asyncio.run(coroutine)


def test_routing_lets_openrouter_choose_within_allowed_precisions():
    assert SETTINGS.routing() == {
        "provider": {"quantizations": ["bf16", "fp16", "fp8"]},
        "usage": {"include": True},
    }
    assert ModelSettings(model_id="openrouter/google/gemini-3.8-flash").routing() == {"usage": {"include": True}}


def test_an_optional_pin_has_no_fallbacks():
    assert PINNED.routing()["provider"] == {"only": ["deepinfra"], "allow_fallbacks": False}


def test_a_checked_reply_records_provider_tokens_cost_and_attempts(client, monkeypatch, tmp_path):
    monkeypatch.setattr(harbor_lite_llm.litellm, "acompletion", fake_acompletion())
    reply = run(client.complete("Classify this.", call_name="gk_r1", response_format={"type": "json_object"}))
    assert reply.text == '{"classification": "conceptual_hint"}'
    assert reply.provider_served == "DeepInfra"
    assert (reply.prompt_tokens, reply.completion_tokens, reply.reasoning_tokens) == (100, 20, 7)
    assert reply.cost_usd == pytest.approx(0.00042)
    assert reply.attempts == 1
    assert reply.settings["provider"] is None
    assert reply.settings["quantizations"] == ("bf16", "fp16", "fp8")
    assert (tmp_path / "gk_r1.json").exists()


def test_a_dropped_temperature_is_refused(client, monkeypatch):
    monkeypatch.setattr(harbor_lite_llm.litellm, "acompletion", fake_acompletion(drop=("temperature",)))
    with pytest.raises(SettingNotApplied, match="temperature"):
        run(client.complete("x", call_name="c"))


def test_missing_routing_restriction_is_refused(client, monkeypatch):
    monkeypatch.setattr(harbor_lite_llm.litellm, "acompletion", fake_acompletion(drop=("provider",)))
    with pytest.raises(SettingNotApplied, match="provider routing"):
        run(client.complete("x", call_name="c"))


def test_any_serving_host_is_recorded_when_openrouter_chooses(client, monkeypatch):
    monkeypatch.setattr(harbor_lite_llm.litellm, "acompletion", fake_acompletion(served="Groq"))
    assert run(client.complete("x", call_name="c")).provider_served == "Groq"


def test_a_different_host_is_an_error_only_when_pinned(tmp_path, monkeypatch):
    original = ModelClient._llm

    def _llm(self):
        llm = original(self)
        llm._supports_response_format = True
        return llm

    monkeypatch.setattr(ModelClient, "_llm", _llm)
    monkeypatch.setattr(harbor_lite_llm.litellm, "acompletion", fake_acompletion(served="Groq"))
    with pytest.raises(ModelCallError, match="not the pinned provider"):
        run(ModelClient(PINNED, tmp_path).complete("x", call_name="c"))


def test_structured_output_unknown_to_litellm_is_refused_before_calling(tmp_path, monkeypatch):
    called = []

    async def never(**kwargs):
        called.append(kwargs)

    monkeypatch.setattr(harbor_lite_llm.litellm, "acompletion", never)
    original = ModelClient._llm

    def _llm(self):
        llm = original(self)
        llm._supports_response_format = False
        return llm

    monkeypatch.setattr(ModelClient, "_llm", _llm)
    with pytest.raises(SettingNotApplied, match="structured output"):
        run(ModelClient(SETTINGS, tmp_path).complete("x", call_name="c", response_format={"type": "json_object"}))
    assert called == []


def test_served_names_match_slugs():
    assert served_matches("DeepInfra", "deepinfra")
    assert served_matches("Google AI Studio", "google-ai-studio")
    assert served_matches("Google", "google-vertex")
    assert not served_matches("Groq", "deepinfra")
    assert not served_matches("Google", "google-ai-studio")


def test_malformed_structured_replies_are_failures():
    assert parse_json_reply('{"a": 1, "b": 2}', ("a",)) == {"a": 1, "b": 2}
    for text in ("not json", "[1, 2]", '{"b": 1}'):
        with pytest.raises(MalformedReply):
            parse_json_reply(text, ("a",))


def test_the_module_reads_no_credentials():
    source = open(model_client.__file__, encoding="utf-8").read()
    assert "os.environ" not in source and "getenv" not in source and ".env" not in source


def test_local_ollama_model_sends_no_openrouter_routing():
    import pytest as _pytest

    from tagent.models.client import ModelSettings, SettingNotApplied, check_sent

    local = ModelSettings(model_id="ollama_chat/llama3.2:1b-instruct-fp16", temperature=0.7)
    assert local.local and local.routing() == {}
    check_sent(local, {"model": "llama3.2:1b-instruct-fp16", "options": {"temperature": 0.7}}, structured=False)
    with _pytest.raises(SettingNotApplied):
        check_sent(local, {"model": "x", "options": {"temperature": 1.0}}, structured=False)
    with _pytest.raises(SettingNotApplied):
        ModelSettings(model_id="ollama_chat/m", quantizations=("bf16",)).routing()
    assert not ModelSettings(model_id="openrouter/x").local
