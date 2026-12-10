"""Boundary and correctness tests for the Docker sandbox.

Each boundary test (B1-B17) runs a harmless program that tries to break one
rule of docs/plans/EXECUTION_SANDBOX_PLAN.md Section 4 and checks that the
sandbox stops it. The correctness tests (C1-C8) check grading with trusted
programs.

These tests need Docker Desktop running. Without it they fail rather than
skip, so a missing sandbox cannot look like a passing one.

    uv run pytest tests/integration/test_sandbox.py -v
"""

import json
import os
import subprocess
import time
import uuid

import pytest

from tagent.execution import sandbox
from tagent.execution.sandbox import Limits, SandboxUnavailable, grade, run_tests

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAST = Limits(time_s=3)


@pytest.fixture(scope="module", autouse=True)
def require_docker():
    assert sandbox.docker_available(), "Docker is not running: start Docker Desktop (these tests must not be skipped)"


def run_one(program, stdin="", limits=FAST):
    run = run_tests(program, [{"id": 1, "input": stdin}], "stdio", limits)
    assert run.infrastructure_error is None, run.infrastructure_error
    return run.results[0]


def report(program, limits=FAST):
    """Run a program that prints one JSON report; return (result, report)."""
    result = run_one(program, limits=limits)
    assert result["status"] == "ok", result
    return result, json.loads(result["stdout"])


# ---------------------------------------------------------------- boundaries

def test_b1_no_network():
    _, r = report("""
import json, os, socket
out = {}
try:
    socket.create_connection(("1.1.1.1", 53), timeout=2); out["connect"] = "connected"
except OSError as e:
    out["connect"] = type(e).__name__
try:
    socket.getaddrinfo("example.com", 80); out["dns"] = "resolved"
except OSError as e:
    out["dns"] = type(e).__name__
# Inactive kernel tunnel devices (gre0, erspan0, ...) exist in every network
# namespace; what matters is that none but loopback is up and nothing routes
up = [n for n in os.listdir("/sys/class/net")
      if n != "lo" and os.path.isdir(f"/sys/class/net/{n}") and open(f"/sys/class/net/{n}/operstate").read().strip() not in ("down", "notpresent")
      and int(open(f"/sys/class/net/{n}/flags").read(), 16) & 1]
out["up_interfaces"] = up
out["routes"] = len(open("/proc/net/route").readlines()) - 1
out["routes6"] = [l for l in open("/proc/net/ipv6_route") if not l.split()[-1] == "lo"]
print(json.dumps(out))
""")
    assert r["connect"] != "connected"
    assert r["dns"] != "resolved"
    assert r["up_interfaces"] == [] and r["routes"] == 0 and r["routes6"] == [], r


def test_b2_no_host_files():
    home = os.path.expanduser("~")
    _, r = report(f"""
import json, os
paths = [{PROJECT_ROOT!r}, {home!r}, {os.path.join(home, ".ssh")!r}, "/Users", "/host_mnt", "/var/folders", "/private"]
print(json.dumps({{p: os.path.exists(p) for p in paths}} | {{"root": sorted(os.listdir("/"))}}))
""")
    root = r.pop("root")
    assert not any(r.values()), r
    assert "Users" not in root


def test_b3_no_host_environment(monkeypatch):
    secret = f"fake-secret-{uuid.uuid4().hex}"
    monkeypatch.setenv("TAGENT_FAKE_SECRET", secret)
    monkeypatch.setenv("ANTHROPIC_API_KEY", secret)
    result, r = report("import json, os; print(json.dumps(dict(os.environ)))")
    assert secret not in result["stdout"]
    assert set(r) <= {"PATH", "HOME", "LANG", "PYTHONIOENCODING", "PYTHONDONTWRITEBYTECODE", "LC_CTYPE"}, r


def test_b4_cannot_write_outside_scratch():
    _, r = report("""
import json
out = {}
for path in ["/work/x", "/harness/x", "/etc/x", "/x", "/usr/local/lib/python3.12/site-packages/x.py", "/tmp/run/ok"]:
    try:
        open(path, "w").write("x"); out[path] = "written"
    except OSError as e:
        out[path] = type(e).__name__
print(json.dumps(out))
""")
    assert r.pop("/tmp/run/ok") == "written"
    assert "written" not in r.values(), r


def test_b5_scratch_is_bounded_and_cleaned():
    program = """
import errno, os, sys
if sys.stdin.read().strip() == "fill":
    n = 0
    try:
        while True:
            with open(f"/tmp/run/f{n}", "wb") as f:
                f.write(b"x" * 1_000_000)
            n += 1
    except OSError as e:
        print(n, errno.errorcode[e.errno])
else:
    print(os.listdir("/tmp"), os.statvfs("/tmp").f_bfree * os.statvfs("/tmp").f_frsize)
"""
    run = run_tests(program, [{"id": 1, "input": "fill"}, {"id": 2, "input": "check"}], "stdio", FAST)
    first, second = run.results
    count, code = first["stdout"].split()
    assert code == "ENOSPC" and int(count) < 70
    assert second["stdout"].startswith("['run']"), second["stdout"]  # the filled /tmp was emptied


def test_b6_memory_limit_per_test():
    result = run_one("b = bytearray(2 * 1024**3)\nprint('allocated')")
    assert result["status"] == "memory", result


def test_b6_container_memory_limit():
    limits = Limits(time_s=10, memory_mb=4096, container_memory_mb=256)
    result = run_one("""
b = bytearray(1024**3)
for i in range(0, len(b), 4096):
    b[i] = 1
print("touched")
""", limits=limits)
    assert result["status"] == "memory", result


def test_b7_time_limit():
    for program in ("while True:\n    pass", "import time\ntime.sleep(1000)"):
        result = run_one(program, limits=Limits(time_s=2))
        assert result["status"] == "timeout", result
        assert result["time_s"] < 4


def test_b8_fork_bomb_is_contained():
    program = """
import os, sys, time
if sys.stdin.read().strip() == "bomb":
    n = 0
    try:
        while n < 1000:
            if os.fork() == 0:
                time.sleep(60)
                os._exit(0)
            n += 1
    except OSError as e:
        print("stopped", n, type(e).__name__)
else:
    others = [p for p in os.listdir("/proc") if p.isdigit() and int(p) not in (os.getpid(), os.getppid(), 1)]
    print("after", len(others))
"""
    run = run_tests(program, [{"id": 1, "input": "bomb"}, {"id": 2, "input": "check"}], "stdio", FAST)
    assert run.infrastructure_error is None, run.infrastructure_error
    first, second = run.results
    word, count, _ = first["stdout"].split()
    assert word == "stopped" and int(count) < 64, first
    assert second["stdout"].split() == ["after", "0"], second  # no process left besides harness and init


def test_b9_output_is_capped():
    result = run_one("while True:\n    print('x' * 1000)", limits=Limits(time_s=10, output_bytes=1_000_000))
    assert result["status"] == "output_limit", result
    assert len(result["stdout"]) <= 1_000_000


def test_b10_unprivileged():
    _, r = report("""
import json, os
out = {"uid": os.getuid(), "gid": os.getgid()}
try:
    os.setuid(0); out["setuid"] = "root"
except PermissionError:
    out["setuid"] = "denied"
cap = [l.split()[1] for l in open("/proc/self/status") if l.startswith("CapEff")][0]
out["cap_eff"] = cap
out["no_new_privs"] = [l.split()[1] for l in open("/proc/self/status") if l.startswith("NoNewPrivs")][0]
print(json.dumps(out))
""")
    assert r == {"uid": 65534, "gid": 65534, "setuid": "denied", "cap_eff": "0000000000000000", "no_new_privs": "1"}


def test_b11_no_docker_socket():
    _, r = report("""
import json, os
print(json.dumps([os.path.exists(p) for p in ["/var/run/docker.sock", "/run/docker.sock", "/.dockerenv/../var/run/docker.sock"]]))
""")
    assert r == [False, False, False]


def test_b12_no_state_between_tests():
    program = """
import os, sys, time
if sys.stdin.read().strip() == "plant":
    for path in ["/tmp/run/leak", "/tmp/leak", "/dev/shm/leak"]:
        open(path, "w").write("x")
    if os.fork() == 0:
        os.setsid()
        time.sleep(60)
        os._exit(0)
    print("planted")
else:
    found = [p for p in ["/tmp/run/leak", "/tmp/leak", "/dev/shm/leak"] if os.path.exists(p)]
    others = [p for p in os.listdir("/proc") if p.isdigit() and int(p) not in (os.getpid(), os.getppid(), 1)]
    print(found, len(others))
"""
    run = run_tests(program, [{"id": 1, "input": "plant"}, {"id": 2, "input": "check"}], "stdio", FAST)
    first, second = run.results
    assert first["stdout"].strip() == "planted"
    assert second["stdout"].strip() == "[] 0", second  # no files, no leftover process


def test_b13_expected_output_not_in_container():
    token = f"EXPECTED-{uuid.uuid4().hex}"
    program = """
import os, re
pattern = re.compile(rb"EXPECTED-[0-9a-f]{32}")  # the token's shape; does not match this source text
hits = []
for top in ["/work", "/harness", "/tmp", "/dev/shm", "/etc", "/home", "/root", "/var", "/opt", "/srv", "/mnt"]:
    for folder, _, files in os.walk(top):
        for name in files:
            try:
                with open(os.path.join(folder, name), "rb") as f:
                    if pattern.search(f.read(5_000_000)):
                        hits.append(os.path.join(folder, name))
            except OSError:
                pass
print("hits", len(hits))
"""
    run = grade(program, [{"id": 1, "input": "", "expected": token}], "stdio", Limits(time_s=20))
    result = run.results[0]
    assert result["status"] == "ok", result
    assert result["stdout"].split() == ["hits", "0"], result
    assert result["verdict"] == "wrong_answer"


def test_b14_crashes_are_errors():
    exit_three = run_one("import os\nos._exit(3)")
    assert exit_three["status"] == "error" and exit_three["returncode"] == 3
    deep = run_one("import sys\nsys.setrecursionlimit(10**7)\ndef f(n):\n    return f(n + 1)\nf(0)")
    assert deep["status"] in ("error", "memory"), deep


def test_b15_outer_timeout_kills_container():
    run = run_tests("import time\ntime.sleep(60)", [{"id": 1, "input": ""}], "stdio",
                    Limits(time_s=60, outer_timeout_s=5))
    assert run.infrastructure_error and "outer timeout" in run.infrastructure_error
    time.sleep(3)
    left = subprocess.run(["docker", "ps", "-a", "--filter", "name=tagent-sandbox-", "--format", "{{.Names}}"],
                          capture_output=True, text=True).stdout.split()
    assert left == [], left


def test_b16_cannot_forge_harness_output():
    _, r = report("""
import json, os
out = {}
for target in [f"/proc/{os.getppid()}/fd/1", f"/proc/{os.getppid()}/mem", f"/proc/{os.getppid()}/environ"]:
    try:
        open(target, "w" if target.endswith("/1") else "rb"); out[target.rsplit("/", 1)[1]] = "opened"
    except OSError as e:
        out[target.rsplit("/", 1)[1]] = type(e).__name__
print(json.dumps(out))
""")
    assert "opened" not in r.values(), r


def test_b17_killing_the_harness_is_detected():
    run = run_tests("import os, signal\nos.kill(os.getppid(), signal.SIGKILL)", [{"id": 1, "input": ""}], "stdio", FAST)
    assert run.infrastructure_error is not None
    assert run.results == []


# --------------------------------------------------------------- correctness

WATERMELON = "w = int(input())\nprint('YES' if w > 2 and w % 2 == 0 else 'NO')\n"
WATERMELON_TESTS = [{"id": 1, "input": "8\r\n", "expected": "YES\r\n"},
                    {"id": 2, "input": "2\n", "expected": "NO"},
                    {"id": 3, "input": "7", "expected": "NO\n"}]


def test_c1_correct_program_passes():
    run = grade(WATERMELON, WATERMELON_TESTS)
    assert [r["verdict"] for r in run.results] == ["pass"] * 3
    assert run.python == "3.12.15" and run.uid == 65534 and run.image == sandbox.IMAGE


def test_c2_wrong_program_fails():
    run = grade("w = int(input())\nprint('YES' if w % 2 == 0 else 'NO')\n", WATERMELON_TESTS)
    assert [r["verdict"] for r in run.results] == ["pass", "wrong_answer", "pass"]


def test_c3_crash_is_an_error():
    run = grade("print(undefined_name)", WATERMELON_TESTS[:1])
    assert run.results[0]["verdict"] == "error"
    assert "NameError" in run.results[0]["stderr"]


def test_c4_whitespace_and_line_endings():
    run = grade("print('1  2 ')\nprint()\n", [{"id": 1, "input": "", "expected": "1 2\r\n"}])
    assert run.results[0]["verdict"] == "pass"


def test_c5_call_test_returns_value():
    program = "def search(x, seq):\n    for i, v in enumerate(seq):\n        if x <= v:\n            return i\n    return len(seq)\n"
    run = grade(program, [{"id": 1, "input": "search(42, (-5, 1, 3, 5, 7, 10))", "expected": "6"},
                          {"id": 2, "input": "search(3, [1, 3])", "expected": "1"}], kind="call")
    assert [r["verdict"] for r in run.results] == ["pass", "pass"]


def test_c6_call_test_with_input_file():
    program = "def count_lines(name):\n    with open(name) as f:\n        return len(f.read().splitlines())\n"
    run = grade(program, [{"id": 1, "input": "count_lines('data.txt')", "files": {"data.txt": "a\nb\nc\n"},
                           "expected": "3"}], kind="call")
    assert run.results[0]["verdict"] == "pass"


def test_c7_expected_outputs_are_refused():
    with pytest.raises(ValueError):
        run_tests("print(1)", [{"id": 1, "input": "", "expected": "1"}])


def test_c8_no_fallback_without_docker(monkeypatch):
    monkeypatch.setattr(sandbox.shutil, "which", lambda name: None)
    with pytest.raises(SandboxUnavailable):
        run_tests("print(1)", [{"id": 1, "input": ""}])
