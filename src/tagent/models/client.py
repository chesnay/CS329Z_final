"""One thin client for every model call (build plan W2; DECISIONS P1 and P2).

Teacher, Gatekeeper, and student all call models through this module, so every
call is pinned, checked, and accounted the same way. It wraps Harbor 0.18.0's
``LiteLLM`` class rather than calling OpenRouter directly.

What it adds to Harbor's wrapper:

- OpenRouter routing settings: by default OpenRouter chooses the host
  (DECISIONS, P1 revised); for open-weight models the allowed weight precisions
  are restricted so no compressed copy serves a call. A single host can still
  be pinned when a researcher asks for it;
- a check of the request actually sent: LiteLLM silently drops parameters it
  believes a model does not support (``drop_params``), and Harbor silently
  replaces structured output with a schema pasted into the prompt for models
  LiteLLM does not know. Either would change an experimental condition
  without notice, so both raise ``SettingNotApplied`` instead;
- the hosting provider that actually served the call, recorded for every call
  (and, when a host is pinned, checked against it);
- reasoning tokens and OpenRouter's reported cost, read from the raw response;
- the number of attempts, since Harbor retries failed calls (up to 3).

API keys are never read here. LiteLLM takes ``OPENROUTER_API_KEY`` from the
process environment, and Harbor's call log stores only a hash of the key.
"""

from __future__ import annotations

import asyncio
import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from harbor.llms.lite_llm import LiteLLM


class ModelCallError(RuntimeError):
    """An infrastructure failure: retried or reported, never a silent change."""


class SettingNotApplied(ModelCallError):
    """A requested setting would not reach, or did not reach, the provider."""


class MalformedReply(ValueError):
    """A structured reply that does not parse. Callers treat it as a failure."""


@dataclass(frozen=True)
class ModelSettings:
    """Everything that defines a model condition. Recorded in every trace.

    ``model_id`` is the LiteLLM name, for example
    ``openrouter/google/gemini-3.8-flash``. ``provider`` optionally pins one
    OpenRouter host slug, for example ``deepinfra``; ``None`` lets OpenRouter
    choose. ``quantizations`` optionally restricts the weight precisions
    OpenRouter may route to, for example ``("bf16", "fp16", "fp8")``.
    """

    model_id: str
    provider: str | None = None
    quantizations: tuple[str, ...] | None = None
    temperature: float | None = None
    reasoning_effort: str | None = None

    @property
    def local(self) -> bool:
        """A model served on this machine by Ollama (``ollama_chat/...``), not via OpenRouter.

        Used only where OpenRouter no longer serves a model (Llama 3.2 1B,
        2026-11-30). Its precision is fixed by the model file (for example the
        ``-fp16`` tag), so OpenRouter routing fields do not apply.
        """
        return self.model_id.startswith("ollama_chat/")

    def routing(self) -> dict[str, Any]:
        """The OpenRouter request fields for host routing, plus usage accounting."""
        if self.local:
            if self.provider or self.quantizations:
                raise SettingNotApplied(f"{self.model_id}: host or precision routing does not apply to a local model")
            return {}
        provider: dict[str, Any] = {}
        if self.provider:
            provider.update({"only": [self.provider], "allow_fallbacks": False})
        if self.quantizations:
            provider["quantizations"] = list(self.quantizations)
        fields: dict[str, Any] = {"usage": {"include": True}}
        if provider:
            fields["provider"] = provider
        return fields


@dataclass
class Reply:
    text: str
    reasoning: str | None
    settings: dict[str, Any]
    provider_served: str | None
    response_id: str | None
    prompt_tokens: int
    completion_tokens: int
    reasoning_tokens: int | None
    cost_usd: float
    latency_sec: float
    attempts: int
    sent: dict[str, Any] = field(default_factory=dict)

    def as_record(self) -> dict[str, Any]:
        return asdict(self)


class _RecordingLiteLLM(LiteLLM):
    """Harbor's wrapper, also keeping each request body and raw response.

    LiteLLM calls ``logger_fn`` before the request (with the body it sends) and
    after the response (with the provider's raw reply). Harbor's own logger
    still writes the call log file.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.events: list[dict[str, Any]] = []

    def _init_logger_fn(self, logging_path: Path):
        harbor_logger = super()._init_logger_fn(logging_path)

        def logger_fn(details: dict[str, Any]) -> None:
            kind = details.get("log_event_type")
            if kind == "pre_api_call":
                body = (details.get("additional_args") or {}).get("complete_input_dict")
                self.events.append({"kind": kind, "body": _plain(body)})
            elif kind == "post_api_call":
                self.events.append({"kind": kind, "raw": details.get("original_response")})
            harbor_logger(details)

        return logger_fn


def _plain(value: Any) -> Any:
    """A JSON-safe copy, so later mutation by LiteLLM cannot change the record."""
    try:
        return json.loads(json.dumps(value, default=str))
    except (TypeError, ValueError):
        return None


def _raw_response(events: list[dict[str, Any]]) -> dict[str, Any]:
    for event in reversed(events):
        if event["kind"] == "post_api_call":
            raw = event.get("raw")
            if isinstance(raw, dict):
                return raw
            if isinstance(raw, str):
                try:
                    parsed = json.loads(raw)
                except ValueError:
                    return {}
                return parsed if isinstance(parsed, dict) else {}
    return {}


def _sent_body(events: list[dict[str, Any]]) -> dict[str, Any]:
    for event in reversed(events):
        if event["kind"] == "pre_api_call" and isinstance(event.get("body"), dict):
            return event["body"]
    return {}


def check_sent(settings: ModelSettings, body: dict[str, Any], structured: bool) -> None:
    """Raise SettingNotApplied unless the request carried every requested setting."""
    if not body:
        raise SettingNotApplied("the request body was not observable, so settings cannot be checked")
    problems = []
    sent_temperature = body.get("temperature", (body.get("options") or {}).get("temperature"))
    if settings.temperature is not None and sent_temperature != settings.temperature:
        problems.append(f"temperature {settings.temperature} was not sent (sent {sent_temperature!r})")
    if settings.reasoning_effort is not None:
        effort = body.get("reasoning_effort") or (body.get("reasoning") or {}).get("effort")
        if effort != settings.reasoning_effort:
            problems.append(f"reasoning effort {settings.reasoning_effort!r} was not sent")
    if structured and not body.get("response_format"):
        problems.append("structured output was requested but no response_format was sent")
    sent_provider = body.get("provider") or (body.get("extra_body") or {}).get("provider")
    if sent_provider != settings.routing().get("provider"):
        problems.append(f"provider routing was not sent as requested (sent {sent_provider!r})")
    if problems:
        raise SettingNotApplied("; ".join(problems))


class ModelClient:
    """Calls one model under fixed settings and returns a checked ``Reply``."""

    def __init__(self, settings: ModelSettings, log_dir: Path):
        self.settings = settings
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def _llm(self) -> _RecordingLiteLLM:
        return _RecordingLiteLLM(
            model_name=self.settings.model_id,
            temperature=self.settings.temperature,
            reasoning_effort=self.settings.reasoning_effort,
            extra_body=self.settings.routing() or None,
        )

    async def complete(
        self,
        prompt: str,
        *,
        call_name: str,
        system: str | None = None,
        response_format: dict[str, Any] | None = None,
    ) -> Reply:
        """One model call. ``call_name`` names the log file, for example ``teacher_r2``."""
        llm = self._llm()
        if response_format is not None and not getattr(llm, "_supports_response_format", False):
            raise SettingNotApplied(
                f"{self.settings.model_id}: LiteLLM does not list structured output for this model, "
                "so Harbor would paste the schema into the prompt instead"
            )
        history = [{"role": "system", "content": system}] if system else []
        started = time.monotonic()
        try:
            response = await llm.call(
                prompt,
                message_history=history,
                response_format=response_format,
                logging_path=self.log_dir / f"{call_name}.json",
            )
        except Exception as error:  # noqa: BLE001 - reported as an infrastructure failure
            raise ModelCallError(f"{self.settings.model_id}: {type(error).__name__}: {error}") from error
        latency = time.monotonic() - started

        body = _sent_body(llm.events)
        check_sent(self.settings, body, structured=response_format is not None)
        raw = _raw_response(llm.events)
        served = "ollama (local)" if self.settings.local else raw.get("provider")
        if served is not None and self.settings.provider and not served_matches(served, self.settings.provider):
            raise ModelCallError(f"served by {served!r}, not the pinned provider {self.settings.provider!r}")

        usage = response.usage
        raw_usage = raw.get("usage") or {}
        details = raw_usage.get("completion_tokens_details") or {}
        cost = raw_usage.get("cost")
        return Reply(
            text=response.content or "",
            reasoning=response.reasoning_content,
            settings=asdict(self.settings),
            provider_served=served,
            response_id=response.response_id or raw.get("id"),
            prompt_tokens=int(usage.prompt_tokens) if usage else int(raw_usage.get("prompt_tokens") or 0),
            completion_tokens=int(usage.completion_tokens) if usage else int(raw_usage.get("completion_tokens") or 0),
            reasoning_tokens=details.get("reasoning_tokens"),
            cost_usd=float(cost) if cost is not None else float(usage.cost_usd if usage else 0.0),
            latency_sec=round(latency, 3),
            attempts=sum(1 for event in llm.events if event["kind"] == "pre_api_call"),
            sent={
                key: body.get(key)
                for key in ("model", "temperature", "provider", "extra_body", "response_format", "reasoning_effort", "reasoning")
            },
        )

    def complete_sync(self, prompt: str, **kwargs) -> Reply:
        return asyncio.run(self.complete(prompt, **kwargs))


def served_matches(served: str, slug: str) -> bool:
    """True when OpenRouter's reported provider name is the pinned slug.

    OpenRouter reports display names ("DeepInfra", "Google AI Studio") while
    requests use slugs ("deepinfra", "google-ai-studio"). Vertex is reported
    as "Google".
    """
    name = served.strip().lower().replace(" ", "-")
    base = slug.split("/")[0].lower()
    return name == base or (base == "google-vertex" and name == "google")


def parse_json_reply(text: str, required: tuple[str, ...]) -> dict[str, Any]:
    """Parse a structured reply. Anything malformed raises MalformedReply."""
    try:
        value = json.loads(text)
    except ValueError as error:
        raise MalformedReply(f"not JSON: {error}") from error
    if not isinstance(value, dict):
        raise MalformedReply("not a JSON object")
    missing = [key for key in required if key not in value]
    if missing:
        raise MalformedReply(f"missing keys: {missing}")
    return value
