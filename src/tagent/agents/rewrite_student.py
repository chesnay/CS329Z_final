"""A one-shot student for Harbor.

Terminus-2 asks the model for a JSON list of terminal keystrokes. A 3B model
spends the whole trial repairing that JSON. This agent asks for the repaired
Python program, writes it to /app/solution.py, and stops. The hidden tests
stay with Harbor's verifier.

Model calls go through tagent.models.client, so every setting is checked and
the serving host is recorded like the teacher's and Gatekeeper's (DECISIONS P1
revised, P2). OpenRouter chooses the host unless ``--agent-kwarg
provider=SLUG`` pins one; ``--agent-kwarg quantizations=bf16,fp16,fp8``
restricts open-weight models to those precisions (P1 revised).
"""

import ast
import json
import re
from typing import override

from harbor.agents.base import BaseAgent
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from tagent.models.client import ModelClient, ModelSettings

_FENCE = re.compile(r"```(?:python|py)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)

_PROMPT = """You are repairing your own Python 3 program. Reply with the complete program and nothing else.

The reply must be valid Python. It must read standard input and write the answer to standard output. Do not explain. Do not use Markdown.

Problem:
{instruction}

Current program:
{source}
"""

_RETRY = """That reply was not a Python program. Reply with only the complete program. Do not explain.

Current program:
{source}
"""


def extract_program(text: str) -> str | None:
    """Return a Python program from a model reply, or None.

    A fenced block wins. Otherwise the whole reply is accepted when it parses
    as a program. A reply that is only a number or a string is rejected.
    """
    fences = [block.strip("\n") for block in _FENCE.findall(text) if block.strip()]
    candidates = fences or ([text.strip()] if text.strip() else [])
    for candidate in reversed(candidates):
        if _is_python_program(candidate):
            return candidate if candidate.endswith("\n") else candidate + "\n"
    return None


def _is_python_program(text: str) -> bool:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return False
    for node in tree.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Constant):
            return True
    return False


class RewriteStudent(BaseAgent):
    """Ask once for a whole program, write it over /app/solution.py, then stop."""

    def __init__(
        self,
        *args,
        temperature: float = 0.7,
        provider: str | None = None,
        quantizations: str | None = None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        self.temperature = float(temperature)
        self.provider = provider or None
        self.quantizations = tuple(q for q in (quantizations or "").split(",") if q) or None

    @staticmethod
    @override
    def name() -> str:
        return "rewrite-student"

    @override
    def version(self) -> str:
        return "1.1.0"

    @override
    async def setup(self, environment: BaseEnvironment) -> None:
        return None

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        if not self.model_name:
            raise ValueError("rewrite-student requires --model")

        source = await self._read_starter(environment)
        settings = ModelSettings(
            model_id=self.model_name,
            provider=self.provider,
            quantizations=self.quantizations,
            temperature=self.temperature,
        )
        client = ModelClient(settings, self.logs_dir)
        prompt = _PROMPT.format(instruction=instruction.strip(), source=source)
        transcript = []
        program = None
        for attempt in (1, 2):
            reply = await client.complete(prompt, call_name=f"call_{attempt}")
            self._add_usage(context, reply)
            program = extract_program(reply.text)
            transcript.append(
                {
                    "attempt": attempt,
                    "temperature": self.temperature,
                    "extracted": program is not None,
                    "reply": reply.text,
                    "call": reply.as_record(),
                }
            )
            if program is not None:
                break
            prompt = _RETRY.format(source=source)

        (self.logs_dir / "rewrite.json").write_text(
            json.dumps(transcript, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        if program is None:
            self.logger.warning("The model did not return a Python program. The starter was left in place.")
            return

        rewritten = self.logs_dir / "rewritten_solution.py"
        rewritten.write_text(program, encoding="utf-8")
        await environment.upload_file(rewritten, "/app/solution.py")

    async def _read_starter(self, environment: BaseEnvironment) -> str:
        result = await environment.exec("cat /app/solution.py", timeout_sec=30)
        if result.return_code != 0:
            detail = (result.stderr or result.stdout or "").strip()
            raise RuntimeError(f"Could not read /app/solution.py: {detail}")
        return result.stdout

    @staticmethod
    def _add_usage(context: AgentContext, reply) -> None:
        context.n_input_tokens = (context.n_input_tokens or 0) + reply.prompt_tokens
        context.n_output_tokens = (context.n_output_tokens or 0) + reply.completion_tokens
        context.cost_usd = (context.cost_usd or 0) + reply.cost_usd
