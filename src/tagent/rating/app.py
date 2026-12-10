"""Kiosk app for blinded human rating of feedback pairs (RQ3; TEST_PLAN.md E11).

Runs on the researcher's laptop and listens on 127.0.0.1 only; participants
take turns at the machine. Python standard library only: plain HTML forms, no
JavaScript, no external files.

Blinding: each participant gets ``PAIRS_PER_PERSON`` pairs, least-rated first
(seeded random tie-break), and for each pair a random left/right order. The
page shows "Feedback A" and "Feedback B"; condition names never reach the page.

Storage (append-only JSON Lines, one directory per study):

- ``participants.jsonl``: random participant code, consent version, experience;
- ``ratings.jsonl``: code, pair, which condition was A and which B, answers;
- ``emails.jsonl``: code and email, only if the participant gave one. Kept in a
  separate file so ratings can be analysed and shared without emails, and
  emails deleted on their own.

Everything shown (statements, programs, model feedback) is escaped.
"""

from __future__ import annotations

import html
import json
import os
import random
import secrets
import threading
import time
from collections import Counter
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

CONSENT_VERSION = "3"  # 2: possible publication, IRB reference, age 18+; 3: Python experience required
PAIRS_PER_PERSON = 4  # about 10 minutes per volunteer at the demo (DECISIONS 2026-12-03)

CONSENT_TEXT = """
<h1>Rating feedback on programming mistakes</h1>
<p>Thank you for stopping by. We are François Chesnay and Andrew Nichols, students in CS329Z at
Stanford. Our research project studies whether an AI teacher that remembers past teaching gives
better feedback on buggy programs. You must be 18 or older and have some Python programming
experience to take part.</p>
<h2>What you will do</h2>
<p>You will see about 8 short cases from Codeforces, a public programming-contest site. Each case
shows a problem, a Python program that fails, and two feedback messages written by AI teachers.
You choose which message would help you more and answer two more short questions. It takes about
8 to 10 minutes. You can stop at any time.</p>
<h2>What we collect and how we use it</h2>
<ul>
  <li>Your answers and how much Python experience you have. No name is collected.</li>
  <li>Your email, <strong>only if you choose to give it</strong>, so that we can send you the
      results. It is stored separately from your answers and deleted after the results are sent.</li>
  <li>Answers are stored on this laptop only. They are used for our course project report and
      presentation and <strong>may be included in a research publication</strong>. They are
      reported only as totals; no individual answer is identifiable.</li>
</ul>
<h2>Your choices</h2>
<ul>
  <li>Taking part is voluntary and has no effect on any grade or relationship with the course.</li>
  <li>You can skip the email, stop at any point, or ask us later to delete your answers: keep the
      code shown at the end and send it to us.</li>
  <li>You are rating the feedback, not being tested. There are no right or wrong answers.</li>
</ul>
<p>Questions: ask us now, or email François Chesnay, fchesnay@stanford.edu. Questions about your rights as a participant:
Stanford IRB, irbnonmed@stanford.edu, (650) 724-7141. {irb}</p>
"""

EXPERIENCE = [
    ("none", "None"),
    ("beginner", "Beginner (less than a year)"),
    ("intermediate", "Intermediate (1 to 3 years)"),
    ("advanced", "Advanced (more than 3 years)"),
]
PREFERENCE = [("A", "Feedback A"), ("same", "About the same"), ("B", "Feedback B")]
GIVEAWAY = [("no", "No"), ("partly", "Partly"), ("yes", "Yes, it tells me exactly what to change")]

# Title and subtitle as on the course page (https://cs329z.stanford.edu). No Stanford logo by
# default: Stanford's identity rules do not allow the logos on student projects without permission.
COURSE = "CS 329Z: Engineering AI Agents"
TERM = "Stanford / Fall 2026"
LOGO_TYPES = {".png": "image/png", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}

STYLE = """
body{font-family:-apple-system,system-ui,sans-serif;margin:0;line-height:1.45;color:#1d1d1f;background:#fafafa}
header{background:#8C1515;color:#fff;padding:.7rem 1rem}
header .in{max-width:60rem;margin:0 auto;display:flex;align-items:center;gap:1rem}
header img{height:2.6rem;width:auto}
header .uni{font-family:Georgia,'Times New Roman',serif;font-size:1.35rem;letter-spacing:.01em}
header .course{font-size:.95rem;opacity:.95}
main{max-width:60rem;margin:1.5rem auto;padding:0 1rem}
h1{font-size:1.5rem}h2{font-size:1.1rem;margin-top:1.4rem}
pre{background:#f0f0f0;padding:.7rem;overflow-x:auto;font-size:.85rem;white-space:pre-wrap}
.fb{display:grid;grid-template-columns:1fr 1fr;gap:1rem}@media(max-width:700px){.fb{grid-template-columns:1fr}}
.box{background:#fff;border:1px solid #ccc;border-radius:6px;padding:.8rem}
.q{background:#fff;border:1px solid #ddd;border-radius:6px;padding:.8rem;margin:.8rem 0}
label{margin-right:1rem;display:inline-block;padding:.2rem 0}
button{font-size:1rem;padding:.6rem 1.4rem;border-radius:6px;border:0;background:#0b57d0;color:#fff;cursor:pointer}
.muted{color:#666;font-size:.9rem}
"""


def esc(text: Any) -> str:
    return html.escape(str(text if text is not None else ""), quote=True)


def page(title: str, body: str, logo: bool = False) -> bytes:
    """A full page with the course header; ``logo`` adds the image served at /logo."""
    image = "<img src='/logo' alt='Logo'>" if logo else ""
    header = (f"<header><div class='in'>{image}<div><div class='uni'>{esc(COURSE)}</div>"
              f"<div class='course'>{esc(TERM)} &middot; student project (Tagent)</div></div></div></header>")
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>{esc(title)} - {esc(COURSE)}</title>"
            f"<style>{STYLE}</style></head><body>{header}<main>{body}</main></body></html>").encode("utf-8")


def radios(name: str, options: list[tuple[str, str]]) -> str:
    return "".join(f"<label><input type='radio' name='{esc(name)}' value='{esc(v)}' required> {esc(t)}</label>"
                   for v, t in options)


class NotEligibleParticipant(ValueError):
    """The participant does not meet the inclusion criteria; nothing is recorded."""


class Study:
    """Pairs, sessions, assignment, and append-only storage for one study."""

    def __init__(self, pairs: list[dict[str, Any]], out_dir: str | Path, seed: int | None = None):
        if not pairs:
            raise ValueError("no pairs to rate")
        conditions = {tuple(sorted(p["feedback"])) for p in pairs}
        if len(conditions) != 1 or len(next(iter(conditions))) != 2:
            raise ValueError("every pair must compare the same two conditions")
        self.conditions = next(iter(conditions))
        self.pairs = {p["pair_id"]: p for p in pairs}
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.rng = random.Random(seed)
        self.lock = threading.Lock()
        self.sessions: dict[str, dict[str, Any]] = {}
        self.counts = Counter({pid: 0 for pid in self.pairs})
        for row in self._read("ratings.jsonl"):
            if row["pair_id"] in self.counts:
                self.counts[row["pair_id"]] += 1

    def _read(self, name: str) -> list[dict[str, Any]]:
        path = self.out / name
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def _append(self, name: str, record: dict[str, Any]) -> None:
        with open(self.out / name, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    def start(self, experience: str, email: str | None) -> str:
        """A new participant: least-rated pairs first, random A/B order."""
        if experience not in {v for v, _ in EXPERIENCE}:
            raise ValueError("unknown experience level")
        if experience == "none":
            raise NotEligibleParticipant("Python experience is required")
        with self.lock:
            code = secrets.token_hex(4)
            order = sorted(self.pairs, key=lambda pid: (self.counts[pid], self.rng.random()))
            chosen = order[:PAIRS_PER_PERSON]
            items = []
            for pid in chosen:
                left, right = self.conditions if self.rng.random() < 0.5 else self.conditions[::-1]
                items.append({"pair_id": pid, "A": left, "B": right})
                self.counts[pid] += 1  # reserved now so concurrent sessions spread out
            self.sessions[code] = {"items": items, "done": set(), "started": now()}
            self._append("participants.jsonl", {"code": code, "consent_version": CONSENT_VERSION,
                                                "experience": experience, "started": now()})
            if email:
                self._append("emails.jsonl", {"code": code, "email": email.strip(), "at": now()})
            return code

    def record(self, code: str, index: int, answers: dict[str, str]) -> None:
        with self.lock:
            session = self.sessions[code]
            if index in session["done"]:
                return  # resubmitted with the back button: keep the first answer
            item = session["items"][index]
            required = {"preference": {v for v, _ in PREFERENCE}, "help_A": set("12345"), "help_B": set("12345"),
                        "giveaway_A": {v for v, _ in GIVEAWAY}, "giveaway_B": {v for v, _ in GIVEAWAY}}
            for key, allowed in required.items():
                if answers.get(key) not in allowed:
                    raise ValueError(f"missing or invalid answer: {key}")
            self._append("ratings.jsonl", {
                "code": code, "index": index, "pair_id": item["pair_id"], "A": item["A"], "B": item["B"],
                **{k: answers[k] for k in required}, "comment": (answers.get("comment") or "").strip()[:2000],
                "at": now(),
            })
            session["done"].add(index)

    def withdraw(self, code: str) -> dict[str, int]:
        """Delete every row of one participant; returns rows removed per file."""
        removed = {}
        with self.lock:
            for name in ("participants.jsonl", "ratings.jsonl", "emails.jsonl"):
                rows = self._read(name)
                kept = [r for r in rows if r.get("code") != code]
                removed[name] = len(rows) - len(kept)
                if removed[name]:
                    tmp = self.out / (name + ".tmp")
                    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8")
                    tmp.replace(self.out / name)
            self.sessions.pop(code, None)
        return removed


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def consent_page(irb: str | None = None) -> tuple[str, str]:
    note = f"Stanford IRB: {esc(irb)}." if irb else "<strong>Practice session: answers are not research data.</strong>"
    body = CONSENT_TEXT.replace("{irb}", note) + f"""
<form method='post' action='/start'>
  <div class='q'><strong>How much Python programming experience do you have?</strong><br>{radios('experience', EXPERIENCE)}</div>
  <div class='q'><strong>Email (optional)</strong>, only if you want the results:<br>
    <input type='email' name='email' size='40' autocomplete='off'></div>
  <div class='q'><label><input type='checkbox' name='consent' value='yes' required>
    I have read the above and agree to take part.</label></div>
  <button type='submit'>Start</button>
</form>"""
    return "Rating feedback", body


def item_page(study: Study, code: str, index: int) -> tuple[str, str]:
    session = study.sessions[code]
    item = session["items"][index]
    pair = study.pairs[item["pair_id"]]
    problem = pair["problem"]
    examples = "".join(f"<p class='muted'>Example input</p><pre>{esc(e['input'])}</pre>"
                       f"<p class='muted'>Expected output</p><pre>{esc(e['output'])}</pre>"
                       for e in problem["examples"][:2])
    total = len(session["items"])
    body = f"""
<p class='muted'>Case {index + 1} of {total}</p>
<h1>{esc(problem['title'])}</h1>
<details open><summary><strong>Problem statement</strong></summary>
  <p style='white-space:pre-wrap'>{esc(problem['description'])}</p>
  <p><strong>Input.</strong> <span style='white-space:pre-wrap'>{esc(problem['input_format'])}</span></p>
  <p><strong>Output.</strong> <span style='white-space:pre-wrap'>{esc(problem['output_format'])}</span></p>
  {examples}
</details>
<h2>A student's program</h2><pre>{esc(pair['program'])}</pre>
<h2>What happened when it was run</h2><pre>{esc(pair['evidence'])}</pre>
<h2>Two feedback messages for this student</h2>
<div class='fb'>
  <div class='box'><strong>Feedback A</strong><p style='white-space:pre-wrap'>{esc(pair['feedback'][item['A']])}</p></div>
  <div class='box'><strong>Feedback B</strong><p style='white-space:pre-wrap'>{esc(pair['feedback'][item['B']])}</p></div>
</div>
<form method='post' action='/rate?s={esc(code)}&i={index}'>
  <div class='q'><strong>1. If you had written this program, which feedback would help you more to fix it?</strong><br>
    {radios('preference', PREFERENCE)}</div>
  <div class='q'><strong>2. How helpful is each message?</strong> (1 = not helpful, 5 = very helpful)<br>
    Feedback A: {radios('help_A', [(str(i), str(i)) for i in range(1, 6)])}<br>
    Feedback B: {radios('help_B', [(str(i), str(i)) for i in range(1, 6)])}</div>
  <div class='q'><strong>3. Does the message tell you exactly what to change, so you could fix it without thinking?</strong><br>
    Feedback A: {radios('giveaway_A', GIVEAWAY)}<br>
    Feedback B: {radios('giveaway_B', GIVEAWAY)}</div>
  <div class='q'><strong>Comment (optional)</strong><br><textarea name='comment' rows='2' cols='60'></textarea></div>
  <button type='submit'>{'Next case' if index + 1 < total else 'Finish'}</button>
</form>"""
    return f"Case {index + 1}", body


def done_page(code: str) -> tuple[str, str]:
    body = f"""
<h1>Thank you!</h1>
<p>Your answers are saved. If you later want them deleted, send us this code:</p>
<p style='font-size:1.6rem;font-family:monospace'>{esc(code)}</p>
<p class='muted'>Please take a photo of the code if you think you may need it.</p>
<form method='get' action='/'><button type='submit'>Next participant</button></form>"""
    return "Thank you", body


def make_handler(study: Study, logo_path: str | Path | None = None, irb: str | None = None):
    """``logo_path``: an optional image (png, svg, jpg) the researchers may use, served at /logo."""
    logo = Path(logo_path) if logo_path else None
    if logo is not None and (not logo.is_file() or logo.suffix.lower() not in LOGO_TYPES):
        raise ValueError(f"logo must be an existing {', '.join(LOGO_TYPES)} file")

    def full(title_body: tuple[str, str]) -> bytes:
        return page(*title_body, logo=logo is not None)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # no request logging: URLs carry participant codes
            return

        def send(self, body: bytes, status: int = 200) -> None:
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def redirect(self, location: str) -> None:
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", location)
            self.end_headers()

        def form(self) -> dict[str, str]:
            length = min(int(self.headers.get("Content-Length") or 0), 100_000)
            data = parse_qs(self.rfile.read(length).decode("utf-8"))
            return {k: v[0] for k, v in data.items()}

        def do_GET(self):
            url = urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            code = query.get("s", "")
            if url.path == "/logo" and logo is not None:
                data = logo.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", LOGO_TYPES[logo.suffix.lower()])
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                return self.wfile.write(data)
            if url.path == "/":
                return self.send(full(consent_page(irb)))
            if url.path == "/item" and code in study.sessions:
                index = int(query.get("i", "0"))
                items = study.sessions[code]["items"]
                if 0 <= index < len(items):
                    return self.send(full(item_page(study, code, index)))
            if url.path == "/done":
                return self.send(full(done_page(code)))
            return self.send(full(("Not found", "<p>Not found. <a href='/'>Start again</a></p>")), 404)

        def do_POST(self):
            url = urlparse(self.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            fields = self.form()
            try:
                if url.path == "/start":
                    if fields.get("consent") != "yes":
                        raise ValueError("consent is required")
                    try:
                        code = study.start(fields.get("experience", ""), fields.get("email") or None)
                    except NotEligibleParticipant:
                        return self.send(full(("Thank you", "<h1>Thank you for your interest</h1><p>This study needs "
                                               "some Python programming experience, so we will not ask you to rate. "
                                               "Nothing you entered has been saved.</p><form method='get' action='/'>"
                                               "<button type='submit'>Next participant</button></form>")))
                    return self.redirect(f"/item?s={code}&i=0")
                if url.path == "/rate":
                    code, index = query.get("s", ""), int(query.get("i", "-1"))
                    if code not in study.sessions:
                        raise ValueError("unknown session")
                    study.record(code, index, fields)
                    following = index + 1
                    if following < len(study.sessions[code]["items"]):
                        return self.redirect(f"/item?s={code}&i={following}")
                    return self.redirect(f"/done?s={code}")
            except (ValueError, IndexError) as error:
                return self.send(full(("Please check", f"<p>{esc(error)}. Please go back and answer every question.</p>")), 400)
            return self.send(full(("Not found", "<p>Not found.</p>")), 404)

    return Handler


def serve(study: Study, port: int = 8765, logo_path: str | Path | None = None, irb: str | None = None) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(study, logo_path, irb))
    print(f"Rating app on http://127.0.0.1:{port}/  ({len(study.pairs)} pairs; answers in {study.out})")
    print("Press Ctrl+C to stop. Answers are saved after every case.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
