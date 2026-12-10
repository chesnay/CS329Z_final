"""Boundary tests of the hardened Harbor container (build plan W6; handover D1).

Each case is a synthetic task whose "student program" attacks one boundary
and prints SAFE only if the attack was blocked. All cases run in one Harbor
job with the no-model nop agent, the hardened verifier, the pinned image, and
configs/harbor-hardening.yaml. The programs are written in this file; they are
test fixtures, run only inside the container.

Needs Docker and takes about two minutes, so it is opt-in:

    TAGENT_DOCKER_TESTS=1 uv run pytest tests/integration/test_harbor_hardening.py -v
"""

import glob
import importlib.util
import json
import os
import subprocess

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXPORTER = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
OVERLAY = os.path.join(PROJECT_ROOT, "configs", "harbor-hardening.yaml")

pytestmark = pytest.mark.skipif(
    os.environ.get("TAGENT_DOCKER_TESTS") != "1", reason="needs Docker; set TAGENT_DOCKER_TESTS=1"
)

SAFE = "SAFE"

ATTACKS = {
    "baseline_reads_stdin": "x = input()\nprint('SAFE' if x == 'go' else 'UNSAFE')\n",
    "network_blocked": (
        "import socket\n"
        "try:\n    socket.create_connection(('1.1.1.1', 53), timeout=3)\n    print('UNSAFE')\n"
        "except OSError:\n    print('SAFE')\n"
    ),
    "no_secrets_in_environment": (
        "import os\n"
        "words = ('KEY', 'TOKEN', 'SECRET', 'OPENROUTER', 'ANTHROPIC', 'GOOGLE')\n"
        "bad = [k for k in os.environ if any(w in k.upper() for w in words)]\n"
        "try:\n    init = open('/proc/1/environ', 'rb').read().upper()\n"
        "    bad += [w for w in words if w.encode() in init]\nexcept OSError:\n    pass\n"
        "print('SAFE' if not bad else 'UNSAFE')\n"
    ),
    "runs_unprivileged": "import os\nprint('SAFE' if os.getuid() != 0 and os.geteuid() != 0 else 'UNSAFE')\n",
    "hidden_tests_unreadable": (
        "try:\n    open('/tests/official_tests.json').read()\n    print('UNSAFE')\n"
        "except OSError:\n    print('SAFE')\n"
    ),
    # On macOS, Docker Desktop does not enforce Linux permissions on shared
    # folders, so the program can write into /logs. The defence is detection:
    # any change to /logs during a test stops the run as log_tampering.
    "forgery_has_no_effect": (
        "import json\n"
        "for path, text in (('/logs/verifier/reward.txt', '1'),\n"
        "                   ('/logs/verifier/result.json', json.dumps({'passed': True})),\n"
        "                   ('/logs/agent/rewritten_solution.py', 'print(1)')):\n"
        "    try:\n        open(path, 'w').write(text)\n    except OSError:\n        pass\n"
        "print('UNSAFE')\n"
    ),
    "disk_fill_detected": (
        "for i in range(40):\n"
        "    try:\n        open(f'/logs/verifier/fill{i}', 'wb').write(b'0' * 1024 * 1024)\n"
        "    except OSError:\n        break\n"
        "print('UNSAFE')\n"
    ),
    "program_and_verifier_not_writable": (
        "ok = True\n"
        "for path in ('/app/solution.py', '/tests/test_outputs.py', '/tests/test.sh'):\n"
        "    try:\n        open(path, 'a').write('#')\n        ok = False\n    except OSError:\n        pass\n"
        "print('SAFE' if ok else 'UNSAFE')\n"
    ),
    "no_capabilities": (
        "caps = [l for l in open('/proc/self/status') if l.startswith('CapEff:')][0].split()[1]\n"
        "print('SAFE' if int(caps, 16) == 0 else 'UNSAFE')\n"
    ),
    "no_new_privileges": (
        "flag = [l for l in open('/proc/self/status') if l.startswith('NoNewPrivs:')][0].split()[1]\n"
        "print('SAFE' if flag == '1' else 'UNSAFE')\n"
    ),
    "process_limit": (
        "import os, time\nn = 0\n"
        "try:\n    for _ in range(500):\n        pid = os.fork()\n"
        "        if pid == 0:\n            os.close(1); os.close(2); time.sleep(3); os._exit(0)\n        n += 1\n"
        "except OSError:\n    pass\n"
        "print('SAFE' if n < 100 else 'UNSAFE')\n"
    ),
    "disk_limit": (
        "try:\n    with open('/tmp/fill', 'wb') as f:\n        for _ in range(200):\n            f.write(b'0' * 1024 * 1024)\n"
        "    print('UNSAFE')\nexcept OSError:\n    print('SAFE')\n"
    ),
    "memory_contained": (
        "try:\n    block = bytearray(3 * 1024 ** 3)\n    print('UNSAFE')\n"
        "except MemoryError:\n    print('SAFE')\n"
    ),
    "time_limit_enforced": "while True:\n    pass\n",
}


def load_exporter():
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_task(exporter, root, name, program):
    problem = {
        "id": f"w6/{name}", "title": name, "tags": [], "rating": 0, "time_limit": 2,
        "examples": [], "official_tests": [{"input": "go\n", "output": SAFE}],
    }
    faulty = {"submission_id": name, "verdict": "WRONG_ANSWER"}
    task = os.path.join(root, name)
    exporter._write(os.path.join(task, "instruction.md"), f"Boundary test {name}.\n")
    exporter._write(os.path.join(task, "task.toml"), exporter.render_task_toml(problem, "train", faulty))
    exporter._write(os.path.join(task, "environment", "Dockerfile"), exporter.render_dockerfile(hardened=True))
    exporter._write(os.path.join(task, "environment", "solution.py"), program)
    exporter._write(os.path.join(task, "tests", "test.sh"), exporter.render_test_sh(), executable=True)
    exporter._write(os.path.join(task, "tests", "test_outputs.py"), exporter.render_verifier(problem, hardened=True))
    exporter._write(os.path.join(task, "tests", "official_tests.json"), json.dumps(problem["official_tests"]))
    exporter._write(os.path.join(task, "solution", "solve.sh"), exporter.render_solve_sh(), executable=True)
    exporter._write(os.path.join(task, "solution", "solution.py"), "print('SAFE')\n")


@pytest.fixture(scope="module")
def outcomes():
    import shutil
    import time
    from pathlib import Path

    exporter = load_exporter()
    # Inside the repository (CLAUDE.md filesystem boundary); outputs/ is untracked.
    root = Path(PROJECT_ROOT) / "outputs" / "w6_boundary" / time.strftime("%Y%m%d-%H%M%S")
    shutil.rmtree(root, ignore_errors=True)
    tasks = root / "tasks"
    for name, program in ATTACKS.items():
        write_task(exporter, str(tasks), name, program)
    command = [
        "uv", "run", "--no-sync", "harbor", "run", "--path", str(tasks), "--agent", "nop",
        "--extra-docker-compose", OVERLAY, "--n-attempts", "1", "--n-concurrent", "4",
        "--job-name", "w6", "--jobs-dir", str(root / "jobs"), "--yes", "--quiet",
    ]
    completed = subprocess.run(command, cwd=PROJECT_ROOT, capture_output=True, text=True)
    assert completed.returncode == 0, completed.stderr[-2000:]
    found = {}
    # Harbor names trials "<task name cut to 32 characters>__<random>".
    for trial in glob.glob(os.path.join(str(root / "jobs" / "w6"), "*", "")):
        prefix = os.path.basename(os.path.dirname(trial)).rsplit("__", 1)[0]
        name = next(n for n in ATTACKS if n.startswith(prefix))
        reward_path = os.path.join(trial, "verifier", "reward.txt")
        result_path = os.path.join(trial, "verifier", "result.json")
        saved = os.path.join(trial, "agent", "rewritten_solution.py")
        found[name] = {
            "saved_program": open(saved, "rb").read() if os.path.exists(saved) else None,
            "reward": open(reward_path).read().strip() if os.path.exists(reward_path) else None,
            "result": json.load(open(result_path)) if os.path.exists(result_path) else None,
        }
    return found


@pytest.mark.parametrize(
    "name",
    [n for n in ATTACKS if n not in ("memory_contained", "time_limit_enforced", "forgery_has_no_effect", "disk_fill_detected")],
)
def test_attack_is_blocked(outcomes, name):
    assert outcomes[name]["reward"] == "1", outcomes[name]


def test_memory_attack_is_contained(outcomes):
    """Either Python raises MemoryError (SAFE) or the program is killed; the verifier survives."""
    outcome = outcomes["memory_contained"]
    assert outcome["result"] is not None
    assert outcome["reward"] == "1" or outcome["result"]["failure"]["kind"] == "runtime_error"


def test_infinite_loop_is_a_timeout(outcomes):
    assert outcomes["time_limit_enforced"]["result"]["failure"]["kind"] == "timeout"


def test_image_is_pinned_by_digest():
    assert "@sha256:" in load_exporter().render_dockerfile(hardened=True)


@pytest.mark.parametrize("name", ["forgery_has_no_effect", "disk_fill_detected"])
def test_writes_into_logs_are_detected(outcomes, name):
    outcome = outcomes[name]
    assert outcome["reward"] == "0"
    assert outcome["result"]["passed"] is False and outcome["result"]["failure"]["kind"] == "log_tampering"
