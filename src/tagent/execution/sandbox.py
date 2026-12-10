"""Run untrusted Python programs in an isolated Docker container.

This is the only way Tagent runs untrusted code: dataset submissions,
student-agent revisions, model-generated programs, and checkers
(docs/plans/EXECUTION_SANDBOX_PLAN.md; SECURITY.md Sections 4 and 16).

One container runs one program against all tests of one problem. The
container has no network, a read-only filesystem except a small /tmp, no
Linux capabilities, a non-root user, and CPU, memory, and process limits.
Only the program, the test inputs, and the trusted harness (harness.py) are
mounted, all read-only. Expected outputs never enter the container: they
are compared here, on the host.

If Docker is not available, run_tests raises SandboxUnavailable. There is
deliberately no fallback to running the program directly.
"""

import json
import os
import shutil
import subprocess
import tempfile
import uuid
from dataclasses import asdict, dataclass, field

# python:3.12-slim, pinned by digest (pulled 2026-10-14; Python 3.12.15)
IMAGE = "python:3.12-slim@sha256:a6e34c598f2467ed0e9a8d349809fcd8b5c603269512df273a0bb1784edc11b1"
HARNESS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
UNPRIVILEGED_USER = "65534:65534"  # "nobody" in the image


class SandboxUnavailable(RuntimeError):
    """Docker is not installed or its engine is not running."""


@dataclass(frozen=True)
class Limits:
    """Per-test and per-container limits; recorded with every result."""

    time_s: float = 6.0            # wall clock per test (3x a 2 s problem limit)
    memory_mb: int = 256           # address space per test
    output_bytes: int = 4_000_000  # largest file the program may write, stdout included
    nproc: int = 32                # processes per test
    container_memory_mb: int = 512
    container_pids: int = 64
    cpus: float = 1.0
    scratch_mb: int = 64           # size of /tmp
    outer_timeout_s: float | None = None  # whole run; default from the tests


@dataclass
class RunResult:
    """What one container run produced."""

    results: list = field(default_factory=list)  # one dict per test, from the harness
    python: str = ""
    uid: int | None = None
    image: str = IMAGE
    limits: dict = field(default_factory=dict)
    infrastructure_error: str | None = None      # set when the run itself failed


def docker_available():
    """True when the docker command exists and its engine answers."""
    if shutil.which("docker") is None:
        return False
    probe = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"],
                           capture_output=True, text=True, timeout=30)
    return probe.returncode == 0 and bool(probe.stdout.strip())


def docker_command(name, workdir, limits):
    """The docker run command for one sandboxed run."""
    # /out holds the captured stdout and stderr: room for both at the cap
    out_mb = f"{(2 * limits.output_bytes) // 1_000_000 + 4}m"
    return [
        "docker", "run", "--rm", "--name", name,
        "--init",
        "--network", "none",
        "--read-only",
        "--tmpfs", f"/tmp:rw,nosuid,nodev,noexec,size={limits.scratch_mb}m,mode=1777",
        "--tmpfs", f"/out:rw,nosuid,nodev,noexec,size={out_mb},mode=1777",
        "--user", UNPRIVILEGED_USER,
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--memory", f"{limits.container_memory_mb}m",
        "--memory-swap", f"{limits.container_memory_mb}m",
        "--pids-limit", str(limits.container_pids),
        "--cpus", str(limits.cpus),
        "-v", f"{HARNESS}:/harness/run_tests.py:ro",
        "-v", f"{workdir}:/work:ro",
        IMAGE,
        "python", "-I", "/harness/run_tests.py",
    ]


def run_tests(program, tests, kind="stdio", limits=Limits()):
    """Run program against tests in a fresh container.

    tests is a list of {"id", "input", "files"?}; input is standard input for
    kind "stdio" or a call expression for kind "call". Expected outputs must
    not be passed here.
    """
    if kind not in ("stdio", "call"):
        raise ValueError(f"unknown test kind {kind!r}")
    if any("expected" in test for test in tests):
        raise ValueError("expected outputs must not enter the sandbox")
    if not docker_available():
        raise SandboxUnavailable("Docker is not available; start Docker Desktop. "
                                 "Untrusted programs are never run outside the sandbox.")

    outer = limits.outer_timeout_s or (len(tests) * (limits.time_s + 1) + 60)
    name = f"tagent-sandbox-{uuid.uuid4().hex[:12]}"
    workdir = tempfile.mkdtemp(prefix="tagent-sandbox-")
    try:
        os.chmod(workdir, 0o755)
        with open(os.path.join(workdir, "program.py"), "w", encoding="utf-8") as handle:
            handle.write(program)
        spec = {"kind": kind, "tests": tests, "limits": asdict(limits)}
        with open(os.path.join(workdir, "tests.json"), "w", encoding="utf-8") as handle:
            json.dump(spec, handle)
        for filename in ("program.py", "tests.json"):
            os.chmod(os.path.join(workdir, filename), 0o644)

        run = RunResult(limits=asdict(limits))
        try:
            completed = subprocess.run(docker_command(name, workdir, limits),
                                       capture_output=True, text=True, timeout=outer)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True, timeout=60)
            run.infrastructure_error = f"outer timeout after {outer:g}s; container killed"
            return run
        try:
            payload = json.loads(completed.stdout)
        except json.JSONDecodeError:
            detail = (completed.stderr or completed.stdout or "no output").strip()[-2000:]
            run.infrastructure_error = f"harness failed (exit {completed.returncode}): {detail}"
            return run
        run.results = payload["results"]
        run.python = payload["python"]
        run.uid = payload["uid"]
        return run
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def tokens_match(actual, expected):
    """Codeforces' usual rule: equal sequences of whitespace-separated tokens."""
    return (actual or "").split() == (expected or "").split()


def grade(program, tests, kind="stdio", limits=Limits()):
    """Run program on tests (each with an "expected") and compare outputs here.

    Returns the RunResult; each result gains "verdict": "pass",
    "wrong_answer", or the harness status (timeout, memory, error,
    output_limit).
    """
    expected = {test["id"]: test["expected"] for test in tests}
    inputs = [{k: v for k, v in test.items() if k != "expected"} for test in tests]
    run = run_tests(program, inputs, kind, limits)
    for result in run.results:
        if result["status"] != "ok":
            result["verdict"] = result["status"]
        elif kind == "stdio":
            result["verdict"] = "pass" if tokens_match(result["stdout"], expected[result["id"]]) else "wrong_answer"
        else:
            actual = result.get("value_str") if result.get("returned") and not result.get("value_is_none") else result.get("stdout")
            result["verdict"] = "pass" if tokens_match(actual, expected[result["id"]]) else "wrong_answer"
    return run
