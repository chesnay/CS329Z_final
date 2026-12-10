"""Run one untrusted program against a list of tests, inside the sandbox.

This file is trusted code. It is mounted read-only into the container by
sandbox.py and runs there as an unprivileged user; it is never run on the
host. It uses only the standard library.

It reads /work/tests.json and the program at /work/program.py, runs each
test in a child process with its own limits, and prints one JSON document
with a result per test. Expected outputs are not in tests.json: the host
compares outputs, so the program cannot read the answers.

The harness makes itself non-dumpable, so the program (which runs as the
same user) cannot open the harness's /proc entries to read its memory or
write into its output. For each test it empties /tmp, /dev/shm, and /out, gives
the child a fresh working folder in /tmp, and applies CPU time, memory, file-size, and process limits. The
child's standard output and error go to files in /out, a separate small
tmpfs, so filling /tmp cannot destroy them; their size is capped by the
file-size limit, so a program printing forever is stopped. After each test,
any process the program left behind is killed.
"""

import ctypes
import json
import os
import resource
import shutil
import signal
import subprocess
import sys
import time

WORK = "/work"
SCRATCH = "/tmp"
OUT = "/out"  # a separate tmpfs, so a program that fills /tmp cannot lose its output
WRITABLE = ("/tmp", "/dev/shm", "/out")
PR_SET_DUMPABLE = 4
STDERR_KEEP = 8_000

# Runs a "call" test: executes the program, evaluates one call, and prints
# a JSON line with the returned value after the program's own output.
CALL_RUNNER = r"""
import io, json, sys, traceback
program, call = sys.argv[1], sys.argv[2]
namespace = {"__name__": "student"}
buffer = io.StringIO()
real_stdout, sys.stdout = sys.stdout, buffer
error = None
returned = False
value = None
try:
    with open(program, encoding="utf-8") as handle:
        exec(compile(handle.read(), program, "exec"), namespace, namespace)
    value = eval(compile(call, "<call>", "eval"), namespace, namespace)
    returned = True
except BaseException:
    error = traceback.format_exc()
sys.stdout = real_stdout
result = {"stdout": buffer.getvalue(), "returned": returned, "error": error}
if returned:
    result["value_repr"] = repr(value)
    result["value_str"] = "" if value is None else str(value)
    result["value_is_none"] = value is None
print(json.dumps(result))
sys.exit(1 if error else 0)
"""


def empty_scratch():
    """Remove everything in /tmp, /dev/shm, and /out, the writable places in the container."""
    for folder in WRITABLE:
        if os.path.isdir(folder):
            _empty(folder)


def _empty(folder):
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        try:
            if os.path.isdir(path) and not os.path.islink(path):
                shutil.rmtree(path, ignore_errors=True)
            else:
                os.remove(path)
        except OSError:
            pass


def kill_strays():
    """Kill every process except this harness and its parent (the init)."""
    keep = {os.getpid(), os.getppid(), 1}
    for _ in range(100):
        found = False
        for name in os.listdir("/proc"):
            if name.isdigit() and int(name) not in keep:
                found = True
                try:
                    os.kill(int(name), signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
        if not found:
            return
        time.sleep(0.05)


def limiter(limits):
    """Return a function that applies the per-test limits in the child."""
    def apply():
        os.setsid()
        cpu = int(limits["time_s"]) + 1
        memory = limits["memory_mb"] * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
        resource.setrlimit(resource.RLIMIT_FSIZE, (limits["output_bytes"], limits["output_bytes"]))
        resource.setrlimit(resource.RLIMIT_NPROC, (limits["nproc"], limits["nproc"]))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    return apply


def read_capped(path, limit):
    try:
        with open(path, "rb") as handle:
            return handle.read(limit).decode("utf-8", errors="replace")
    except OSError:
        return ""


def run_one(test, kind, limits):
    empty_scratch()
    cwd = os.path.join(SCRATCH, "run")
    out = os.path.join(OUT, "test")
    os.makedirs(cwd)
    os.makedirs(out)
    for name, contents in (test.get("files") or {}).items():
        with open(os.path.join(cwd, os.path.basename(name)), "w", encoding="utf-8") as handle:
            handle.write(contents)

    if kind == "stdio":
        command = [sys.executable, "-I", os.path.join(WORK, "program.py")]
        stdin_text = test.get("input") or ""
    else:
        command = [sys.executable, "-I", "-c", CALL_RUNNER, os.path.join(WORK, "program.py"), test["input"]]
        stdin_text = ""
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": cwd, "LANG": "C.UTF-8",
           "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}

    stdin_path = os.path.join(out, "stdin")
    with open(stdin_path, "w", encoding="utf-8") as handle:
        handle.write(stdin_text)
    stdout_path = os.path.join(out, "stdout")
    stderr_path = os.path.join(out, "stderr")
    timed_out = False
    started = time.monotonic()
    with open(stdin_path, "rb") as stdin, open(stdout_path, "wb") as stdout, open(stderr_path, "wb") as stderr:
        child = subprocess.Popen(command, stdin=stdin, stdout=stdout, stderr=stderr, cwd=cwd, env=env,
                                 preexec_fn=limiter(limits), close_fds=True)
        try:
            returncode = child.wait(timeout=limits["time_s"])
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            returncode = child.wait()
    elapsed = time.monotonic() - started
    kill_strays()

    stdout_text = read_capped(stdout_path, limits["output_bytes"])
    stderr_text = read_capped(stderr_path, 1_000_000)
    if timed_out or returncode == -signal.SIGXCPU:
        status = "timeout"
    elif returncode == -signal.SIGXFSZ or os.path.getsize(stdout_path) >= limits["output_bytes"]:
        # CPython ignores SIGXFSZ, so a capped write usually ends in an
        # OSError instead; the full-size output file shows the cap was hit
        status = "output_limit"
    elif returncode == -signal.SIGKILL or "MemoryError" in stderr_text:
        status = "memory"
    elif returncode != 0:
        status = "error"
    else:
        status = "ok"

    result = {"id": test.get("id"), "status": status, "returncode": returncode,
              "time_s": round(elapsed, 3), "stderr": stderr_text[-STDERR_KEEP:]}
    if kind == "call" and status in ("ok", "error"):
        lines = stdout_text.rstrip("\n").rsplit("\n", 1)
        try:
            call = json.loads(lines[-1])
            result.update(stdout=call["stdout"], returned=call["returned"], call_error=call["error"],
                          value_repr=call.get("value_repr"), value_str=call.get("value_str"),
                          value_is_none=call.get("value_is_none"))
        except (ValueError, KeyError, IndexError):
            result["stdout"] = stdout_text
    else:
        result["stdout"] = stdout_text
    return result


def main():
    if ctypes.CDLL(None, use_errno=True).prctl(PR_SET_DUMPABLE, 0, 0, 0, 0) != 0:
        raise SystemExit("could not make the harness non-dumpable")
    with open(os.path.join(WORK, "tests.json"), encoding="utf-8") as handle:
        spec = json.load(handle)
    results = [run_one(test, spec["kind"], spec["limits"]) for test in spec["tests"]]
    empty_scratch()
    print(json.dumps({"python": sys.version.split()[0], "uid": os.getuid(), "results": results}))


if __name__ == "__main__":
    main()
