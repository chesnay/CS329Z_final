"""Smoke test of the model client against each configured model (W2 acceptance).

One short call per model. Checks the routing settings sent, the provider that served
the call, structured output where configured, and token and cost accounting. It
prints a summary and writes call logs; it never prints credentials. The key
comes from the process environment. Note that importing LiteLLM loads the
repository's .env automatically (litellm/__init__.py), so a plain run from the
repository root already has the key:

    uv run --no-sync python scripts/smoke_models.py

About five calls; well under US$0.05 in total.
"""

import argparse
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.models.client import ModelCallError, ModelClient, ModelSettings, parse_json_reply  # noqa: E402

SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "smoke",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {"answer": {"type": "integer"}},
            "required": ["answer"],
            "additionalProperties": False,
        },
    },
}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=os.path.join(PROJECT_ROOT, "configs", "models.json"))
    parser.add_argument("--out", default=os.path.join(PROJECT_ROOT, "outputs", "smoke_models"))
    parser.add_argument("--only", nargs="*", help="model keys to test")
    args = parser.parse_args()
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("OPENROUTER_API_KEY is not set in this process. Run with uv's --env-file.")
    with open(args.config, encoding="utf-8") as handle:
        models = json.load(handle)["models"]
    results = {}
    for key, entry in models.items():
        if args.only and key not in args.only:
            continue
        settings = ModelSettings(
            model_id=entry["model_id"],
            provider=entry.get("provider"),
            quantizations=tuple(entry["quantizations"]) if entry.get("quantizations") else None,
            temperature=entry.get("temperature"),
            reasoning_effort=entry.get("reasoning_effort"),
        )
        client = ModelClient(settings, os.path.join(args.out, key))
        structured = entry.get("structured", False)
        prompt = "What is 17 + 25? Reply as JSON with the key answer." if structured else "What is 17 + 25? Reply with the number only."
        try:
            reply = client.complete_sync(prompt, call_name="smoke", response_format=SCHEMA if structured else None)
            ok_answer = (parse_json_reply(reply.text, ("answer",))["answer"] == 42) if structured else ("42" in reply.text)
            results[key] = {
                "status": "ok",
                "answer_correct": ok_answer,
                "provider_served": reply.provider_served,
                "tokens": [reply.prompt_tokens, reply.completion_tokens, reply.reasoning_tokens],
                "cost_usd": reply.cost_usd,
                "attempts": reply.attempts,
                "latency_sec": reply.latency_sec,
                "sent": reply.sent,
            }
        except (ModelCallError, ValueError) as error:
            results[key] = {"status": "failed", "error": f"{type(error).__name__}: {error}"[:600]}
        print(f"{key}: {json.dumps(results[key], default=str)}", flush=True)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2, default=str)
        handle.write("\n")


if __name__ == "__main__":
    main()
