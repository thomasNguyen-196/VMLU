"""Run MC-119 (openspec change diagnostic-agent-muse): the legal agent design (MC-116's arms plus MC-117's OMPS on
MC-115's 646 items) and the reading agent design (MC-118 on Reading-400) with Muse Spark 1.3 Contributor through
OpenCode Go chat completions, reasoning effort xhigh on every request, two draws.

From the repo root:
  .venv/bin/python -m code_benchmark.run_agent_muse --part legal|reading            # offline preflight, endpoint_calls=0
  .venv/bin/python -m code_benchmark.run_agent_muse --selftest [--capture]          # scripted servers, offline
  .venv/bin/python -m code_benchmark.run_agent_muse --smoke --execute               # design §6, one attempt at a time
  .venv/bin/python -m code_benchmark.run_agent_muse --part legal --execute [--resume]
  .venv/bin/python -m code_benchmark.run_agent_muse --clear-pause --amendment <id>  # after a registered amendment

Agent attempts go through MC-112's (dsh) and MC-113's (omp) sandboxes and proxies unchanged, with MC-116's MiMo route
specifications carrying Muse's model id (diagnostic_agent_muse.harness_protocols). Every Muse request of this card,
agent or direct, passes one loopback `EffortRelay` between the proxy (or the direct client) and OpenCode Go. The relay:

* adds `reasoning_effort: "xhigh"` and refuses a request that already carries `reasoning_effort`, `reasoning` or
  `thinking` (`refused_effort`), so neither harness can set an effort of its own;
* reads every non-200 reply: one naming a content policy (or a 403 naming `user_blocked`) trips the refusal pause
  (design §5): `all_res/diagnostic_agent_muse/PAUSED.json` is written and every later request is answered 503
  `refused_paused` without being forwarded, so no in-flight attempt sends another request;
* never logs prompt text.

The refused attempt is recorded with status complete and outcome `refused` (terminal: `--resume` never re-sends it)
and is fatal, so the engine schedules nothing new. No launch, resume or smoke test starts while the pause file exists;
only `--clear-pause` with a registered amendment whose `pause_at` equals the file's `at` moves it aside. At most one
attempt per item is in flight (per-item lock), at most 4 in all. The legal part runs first, then the reading part.

Provider errors otherwise follow MC-116's design §5 (rlm.provider_verdict): a 429 or 401/402/403/404 halts the launch;
a 400 naming no content policy is technical, and more than 20 attempts with one halt the run.
"""
from __future__ import annotations

import argparse
import dataclasses
import http.client
import json
import re
import shutil
import tempfile
import threading
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

try:
    from code_benchmark import diagnostic_agent_muse as am
    from code_benchmark import diagnostic_legal_agent as la
    from code_benchmark import diagnostic_legal_agent_draws as ld
    from code_benchmark import diagnostic_legal_agent_mimo as lm
    from code_benchmark import diagnostic_legal_agent_omp_prompt as lp
    from code_benchmark import diagnostic_legal_agent_v2 as l2
    from code_benchmark import diagnostic_prospective as dp
    from code_benchmark import diagnostic_reading_agent as ra
    from code_benchmark import dsh_proxy as px
    from code_benchmark import omp_trajectory as ot
    from code_benchmark import run_diagnostic_prospective as pr
    from code_benchmark import run_legal_agent as rla
    from code_benchmark import run_legal_agent_draws as rld
    from code_benchmark import run_legal_agent_mimo as rlm
    from code_benchmark import run_legal_agent_omp as rlo
    from code_benchmark import run_legal_agent_omp_prompt as rlp
    from code_benchmark import run_legal_agent_v2 as rl2
    from code_benchmark import run_reading_agent as rra
    from code_benchmark import run_weakness_map as rwm
    from code_benchmark import vi_multimodel as v1
    from code_benchmark import vi_multimodel_expansion as v2
    from code_benchmark import vi_reading_v3 as v3
except ImportError:  # executed from code_benchmark/
    import diagnostic_agent_muse as am  # type: ignore[no-redef]
    import diagnostic_legal_agent as la  # type: ignore[no-redef]
    import diagnostic_legal_agent_draws as ld  # type: ignore[no-redef]
    import diagnostic_legal_agent_mimo as lm  # type: ignore[no-redef]
    import diagnostic_legal_agent_omp_prompt as lp  # type: ignore[no-redef]
    import diagnostic_legal_agent_v2 as l2  # type: ignore[no-redef]
    import diagnostic_prospective as dp  # type: ignore[no-redef]
    import diagnostic_reading_agent as ra  # type: ignore[no-redef]
    import dsh_proxy as px  # type: ignore[no-redef]
    import omp_trajectory as ot  # type: ignore[no-redef]
    import run_diagnostic_prospective as pr  # type: ignore[no-redef]
    import run_legal_agent as rla  # type: ignore[no-redef]
    import run_legal_agent_draws as rld  # type: ignore[no-redef]
    import run_legal_agent_mimo as rlm  # type: ignore[no-redef]
    import run_legal_agent_omp as rlo  # type: ignore[no-redef]
    import run_legal_agent_omp_prompt as rlp  # type: ignore[no-redef]
    import run_legal_agent_v2 as rl2  # type: ignore[no-redef]
    import run_reading_agent as rra  # type: ignore[no-redef]
    import run_weakness_map as rwm  # type: ignore[no-redef]
    import vi_multimodel as v1  # type: ignore[no-redef]
    import vi_multimodel_expansion as v2  # type: ignore[no-redef]
    import vi_reading_v3 as v3  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parents[1]
CARD_ID = "MC-119"
OUTPUT_ROOT = am.WORK_ROOT / "run"
SMOKE_ROOT = am.WORK_ROOT / "smoke"
SELFTEST_ROOT = am.WORK_ROOT / "selftest"
PAUSE_PATH = am.WORK_ROOT / "PAUSED.json"
PAUSE_ARCHIVE = am.WORK_ROOT / "pauses"
PROFILE_IDS = {"legal": "muse-spark-1-3-legal-agent", "reading": "muse-spark-1-3-reading-agent"}
HARNESS_OF = {"DSHF": "dsh", "OMPF": "omp", "OMPS": "omp", "B": "direct", "C": "direct", "O": "direct"}
EFFORT_FIELDS = ("reasoning_effort", "reasoning", "thinking")
REFUSAL_MARKERS = ("content management policy", "content policy")
REFUSED_PAUSED = "refused_paused"
REFUSED_EFFORT = "refused_effort"
CHAT_PATH = "/v1/chat/completions"
_HOP = frozenset({"host", "content-length", "accept-encoding", "connection", "keep-alive", "transfer-encoding", "te",
                  "trailer", "upgrade", "proxy-authorization", "proxy-connection"})


def _fail(message: str) -> SystemExit:
    return SystemExit(f"Error: {message}")


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def harness_of(arm: str) -> str:
    if arm not in HARNESS_OF:
        raise _fail(f"arm {arm!r} has no path in MC-119")
    return HARNESS_OF[arm]


def spec_key(arm: str) -> str:
    return "dsh" if arm == "DSHF" else arm


def session_id(part: str, run_key: str, attempt: int | None = None) -> str:
    """One OpenCode Go routing session per try of an agent attempt; one per direct attempt."""
    tail = f"-t{attempt}" if attempt is not None else ""
    return f"vmlu-mc119-{part[0]}-{v1.sha256_bytes(run_key.encode('utf-8'))[:16]}{tail}"


# ---------------------------------------------------------------- refusals and the pause (design §5)

def error_fields(text: str) -> tuple[str, str, str]:
    """(code, type, message) of an error body, lowercased; the whole text as the message when it is not JSON."""
    try:
        body = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return "", "", str(text or "").lower()[:4000]
    if isinstance(body, dict) and isinstance(body.get("error"), dict):
        body = body["error"]
    if not isinstance(body, dict):
        return "", "", str(text).lower()[:4000]
    return tuple(str(body.get(name) or "").lower() for name in ("code", "type", "message"))  # type: ignore[return-value]


def refusal_code(status: int | None, text: str) -> str | None:
    """A short code when a non-200 reply is a content-policy refusal or an account block, else None."""
    if not status or status == 200:
        return None
    code, kind, message = error_fields(text)
    if "content_policy" in code or "content_policy" in kind or any(marker in message for marker in REFUSAL_MARKERS):
        return code or kind or "content_policy"
    if status == 403 and any("user_blocked" in value for value in (code, kind, message)):
        return code or "user_blocked"
    return None


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    temporary.replace(path)


class PauseState:
    """The refusal pause: a process-wide event plus the pause file, which also blocks later processes."""

    def __init__(self, path: Path = PAUSE_PATH):
        self.path = path
        self._event = threading.Event()
        self._lock = threading.Lock()

    def is_set(self) -> bool:
        return self._event.is_set() or self.path.exists()

    def trip(self, info: dict[str, Any]) -> None:
        with self._lock:
            first = not self._event.is_set() and not self.path.exists()
            self._event.set()
            if first:
                _atomic_json(self.path, {"card": CARD_ID, "at": now(), **info, "later": []})
                return
            try:
                current = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                current = {"card": CARD_ID, "at": now(), "later": []}
            current.setdefault("later", []).append({"at": now(), **info})
            _atomic_json(self.path, current)


class EffortRelay:
    """Loopback relay between MC-112's proxy (or the direct client) and the API root (module docstring)."""

    def __init__(self, upstream: str, pause: PauseState, log_path: Path, *, effort: str = am.EFFORT,
                 timeout: float = 660.0, session_header: str = "x-opencode-session"):
        target = urlsplit(upstream)
        if target.scheme not in ("http", "https") or not target.hostname:
            raise ValueError("the relay's upstream must be an http(s) API root")
        self.target, self.pause, self.log_path, self.effort = target, pause, log_path, effort
        self.timeout, self.session_header = timeout, session_header
        self.records: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._n = 0
        relay = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 - the base class's name
                return

            def do_GET(self) -> None:  # noqa: N802 - http.server's naming
                relay.reply(self, 404, "refused_path", "only POST /v1/chat/completions")

            def do_POST(self) -> None:  # noqa: N802
                relay.handle(self)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, name="mc119-effort-relay", daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server.server_address[1]}/v1"

    def __enter__(self) -> EffortRelay:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.thread.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.server.shutdown()
        self.server.server_close()

    def _record(self, record: dict[str, Any]) -> None:
        with self._lock:
            self.records.append(record)
            with self.log_path.open("a", encoding="utf-8") as out:
                out.write(json.dumps(record, ensure_ascii=False) + "\n")

    @staticmethod
    def reply(handler: BaseHTTPRequestHandler, status: int, code: str, message: str) -> None:
        payload = json.dumps({"error": {"code": code, "type": "mc119_relay", "message": message}}).encode()
        handler.send_response(status)
        handler.send_header("Content-Type", "application/json")
        handler.send_header("Content-Length", str(len(payload)))
        handler.end_headers()
        handler.wfile.write(payload)

    def handle(self, handler: BaseHTTPRequestHandler) -> None:
        with self._lock:
            self._n += 1
            n = self._n
        raw = handler.rfile.read(int(handler.headers.get("Content-Length") or 0))
        record: dict[str, Any] = {"n": n, "at": time.time(), "session": handler.headers.get(self.session_header) or ""}
        start = time.monotonic()
        try:
            if self.pause.is_set():
                record["outcome"] = REFUSED_PAUSED
                return self.reply(handler, 503, REFUSED_PAUSED, "MC-119 is paused after a refusal")
            if handler.path != CHAT_PATH:
                record["outcome"] = "refused_path"
                return self.reply(handler, 404, "refused_path", f"POST {handler.path}")
            try:
                body = json.loads(raw)
            except json.JSONDecodeError:
                body = None
            if not isinstance(body, dict):
                record["outcome"] = "refused_body"
                return self.reply(handler, 400, "refused_body", "body is not a JSON object")
            present = [name for name in EFFORT_FIELDS if name in body]
            record.update({"model": body.get("model"), "stream": bool(body.get("stream")), "harness_effort": present})
            if present:
                record["outcome"] = REFUSED_EFFORT
                return self.reply(handler, 400, REFUSED_EFFORT, f"the request already carries {present}")
            record["effort_added"] = self.effort
            self._forward(handler, {**body, "reasoning_effort": self.effort}, record)
        finally:
            record["latency_s"] = round(time.monotonic() - start, 3)
            self._record(record)

    def _forward(self, handler: BaseHTTPRequestHandler, sent: dict[str, Any], record: dict[str, Any]) -> None:
        payload = json.dumps(sent, ensure_ascii=False).encode("utf-8")
        headers = {key: value for key, value in handler.headers.items() if key.lower() not in _HOP}
        headers.update({"Content-Type": "application/json", "Accept-Encoding": "identity"})
        target = self.target
        connection_class = http.client.HTTPSConnection if target.scheme == "https" else http.client.HTTPConnection
        connection = connection_class(target.hostname or "", target.port, timeout=self.timeout)
        started = False
        try:
            connection.request("POST", target.path.rstrip("/") + "/chat/completions", body=payload, headers=headers)
            response = connection.getresponse()
            record["status"] = response.status
            if response.status != 200:
                text = response.read(65536)
                decoded = text.decode("utf-8", errors="replace")
                code = refusal_code(response.status, decoded)
                record.update({"outcome": "refused" if code else "upstream_error",
                               "error_code": error_fields(decoded)[0] or None})
                if code:
                    self.pause.trip({"reason": code, "status": response.status, "session": record["session"],
                                     "relay_request": record["n"]})
                handler.send_response(response.status)
                handler.send_header("Content-Type", response.getheader("Content-Type") or "application/json")
                handler.send_header("Content-Length", str(len(text)))
                handler.end_headers()
                handler.wfile.write(text)
                return
            handler.send_response(200)
            started = True
            handler.send_header("Content-Type", response.getheader("Content-Type") or "application/json")
            handler.send_header("Cache-Control", "no-cache")
            handler.end_headers()
            size = 0
            while True:
                chunk = response.read1(65536)
                if not chunk:
                    break
                size += len(chunk)
                handler.wfile.write(chunk)
                handler.wfile.flush()
            record.update({"outcome": "ok", "bytes": size})
        except (OSError, http.client.HTTPException) as exc:
            record.update({"outcome": "network", "error_type": type(exc).__name__})
            if not started:
                try:
                    self.reply(handler, 502, "upstream_unreachable", type(exc).__name__)
                except OSError:
                    pass
        finally:
            connection.close()


class PolicyUpstream(rlo.ScriptedUpstream):
    """MC-113's scripted server whose steps may also be `{"refuse": code}`: that request is answered 400 with an error
    body naming the code and the provider's message (the self-test and the tests; never a real endpoint)."""

    def __init__(self, script: list[dict[str, Any]], model: str = "fake-model.gguf"):
        super().__init__(script, model)
        self.server.server_close()
        fake = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def do_POST(self) -> None:  # noqa: N802
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
                with fake._lock:  # noqa: SLF001
                    fake.requests.append(body)
                    fake.headers.append({key.lower(): value for key, value in self.headers.items()})
                    index = len(fake.requests) - 1
                step = fake.script[index] if index < len(fake.script) else {"text": "Đáp án: A"}
                if "refuse" in step or "status" in step:
                    error = ({"code": step["refuse"], "message": "The prompt triggered our content management policy."}
                             if "refuse" in step else {"message": "scripted failure"})
                    payload = json.dumps({"error": error}).encode()
                    self.send_response(400 if "refuse" in step else int(step["status"]))
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                for event in fake.events(step, index):
                    data = f"data: {event}\n\n".encode()
                    self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
                    self.wfile.flush()
                self.wfile.write(b"0\r\n\r\n")

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)


# ---------------------------------------------------------------- verdicts

def muse_verdict(verdict: dict[str, Any], records: list[dict[str, Any]], run_key: str,
                 bad: rlm.BadRequests) -> dict[str, Any]:
    """MC-116's verdict with this card's refusal pause read first: a refused request makes the attempt terminal
    (`refused`, fatal); a request the relay turned away because of the pause or an effort field halts the launch."""
    for record in records:
        if record.get("outcome") in ("upstream_4xx", "upstream_5xx"):
            code = refusal_code(record.get("status"), str(record.get("error_body") or ""))
            if code:
                return {**verdict, "status": "complete", "outcome": "refused", "raw_response": "",
                        "error_type": f"refused:{code}", "fatal": True, "refused_request": record.get("n")}
    for record in records:
        code = error_fields(str(record.get("error_body") or ""))[0]
        if code in (REFUSED_PAUSED, REFUSED_EFFORT):
            error_type = "halted_paused" if code == REFUSED_PAUSED else REFUSED_EFFORT
            return {**verdict, "status": "request_error", "outcome": "technical", "error_type": error_type,
                    "fatal": True}
    return rlm.provider_verdict(verdict, records, run_key, bad)


# ---------------------------------------------------------------- one attempt

@dataclass
class AttemptContext:
    """Everything an attempt needs besides its item: passed to the engine as its `client`."""
    part: str
    harnesses: dict[str, Any]             # "dsh" -> rla.Harness; "OMPF", "OMPS" -> rlo.Harness
    protocols: dict[str, dict[str, Any]]  # "dsh", "OMPF", "OMPS"
    docs: dict[str, Path]                 # corpus name -> docs directory ("reading" for the reading part)
    corpus_of: dict[str, str]             # item key -> corpus name (legal part)
    output: Path
    proxies: dict[str, px.ProxyConfig]
    session_header: str
    profile_id: str
    card_id: str
    model_id: str
    passage_of: dict[str, int] = field(default_factory=dict)
    client: Any = None                    # the OpenAI client of the direct arms (through the relay)

    def docs_for(self, item: v1.EvalItem) -> Path:
        if self.part == "reading":
            return self.docs["reading"]
        key = f"{item.dataset_id}:{item.item_id}"
        if key not in self.corpus_of:
            raise _fail(f"{key} has no corpus in the manifest")
        return self.docs[self.corpus_of[key]]


def run_agent(context: AttemptContext, item: v1.EvalItem, arm: str) -> tuple[dict[str, Any], dict[str, Any], Path, int]:
    """One sandboxed attempt with a fresh routing session: (result, verdict, attempt dir, stalls)."""
    base_dir = context.output / "attempts" / rla.safe_key(item.run_key)
    tries = len(list(base_dir.glob("try-*"))) if base_dir.is_dir() else 0
    attempt_dir = base_dir / f"try-{tries + 1}"
    key = spec_key(arm)
    config = rlm.with_session(context.proxies[key], context.session_header,
                              session_id(context.part, item.run_key, tries + 1))
    spec = context.protocols[key]
    if arm == "DSHF":
        result = rla.run_sandboxed(context.harnesses["dsh"], context.docs_for(item), attempt_dir, item.prompt, config,
                                   spec["proxy"]["wall_clock_seconds"])
        stalls = rlp.mark_stalls(result["records"])
        return result, rla.classify(result), attempt_dir, stalls
    result = rlo.run_sandboxed(context.harnesses[key], context.docs_for(item), attempt_dir, item.prompt, config,
                               rlo.rules_for(spec, item.prompt), spec["proxy"]["wall_clock_seconds"])
    stalls = rlp.mark_stalls(result["records"])
    return result, rlo.classify(result), attempt_dir, stalls


def identity_row(item: v1.EvalItem, context: AttemptContext, arm: str, shard: int, lane: int) -> dict[str, Any]:
    harness = harness_of(arm)
    key = f"{item.dataset_id}:{item.item_id}"
    row = {"run_key": item.run_key, "item_key": key, "dataset_id": item.dataset_id, "item_id": item.item_id,
           "replicate_id": item.replicate_id, "arm": arm,
           "part": rl2.part_of(item) if context.part == "legal" else "S", "harness": harness,
           "phase": am.PHASES[context.part], "profile_id": context.profile_id, "protocol_id": am.PROTOCOL_ID,
           "measurement_card_id": context.card_id, "model_id": context.model_id, "shard": shard, "lane": lane,
           "prompt_sha256": v1.sha256_bytes(item.prompt.encode("utf-8")), "raw_prompt": item.prompt,
           "raw_response": "", "reasoning_effort_sent": am.EFFORT, "seed_sent": None}
    if context.part == "legal":
        row["corpus"] = context.corpus_of.get(key)
    if harness == "direct":
        row["transport"] = "direct-api"
    else:
        spec, proxy = context.protocols[spec_key(arm)]["harness"], context.proxies[spec_key(arm)]
        row.update({"transport": "dsh-headless" if harness == "dsh" else "omp-json",
                    "api_protocol": spec["api_protocol"], "temperature_sent": proxy.temperature,
                    "max_tokens": spec.get("max_tokens") or spec.get("max_completion_tokens")})
    return row


def blocked_row(item: v1.EvalItem, context: AttemptContext, arm: str, shard: int, lane: int,
                error_type: str) -> dict[str, Any]:
    """A row written without a request, with every identity field the engine and `--resume` read (MC-117's fix)."""
    stamp = pr.base.now()
    return {**identity_row(item, context, arm, shard, lane), "status": "request_error", "outcome": "technical",
            "finish_reason": "error", "error_type": error_type, "fatal": True, "latency_s": 0.0,
            "started_at": stamp, "finished_at": stamp}


HALTING_STATUSES = rlm.HALTING_STATUSES


def make_direct(protocol: dict[str, Any], part: str, card_id: str, guard: pr.BudgetGuard, outage: pr.OutageGuard,
                pin: rwm.ModelPin, bad: rlm.BadRequests, pause: PauseState):
    """Muse's direct request through the relay (which adds the effort): chat completions, no streaming, "Answer the
    user's question.", temperature 1.0, cap 16,000, one session per attempt."""
    spec, model, header = protocol["direct"], protocol["model"], protocol["model"]["session_header"]

    def request(client: Any, item: v1.EvalItem, shard: int, lane: int) -> dict[str, Any]:
        cap = spec["max_completion_tokens"]
        row: dict[str, Any] = {
            "run_key": item.run_key, "item_key": f"{item.dataset_id}:{item.item_id}", "dataset_id": item.dataset_id,
            "item_id": item.item_id, "replicate_id": item.replicate_id, "arm": dp.arm_of_replicate(item.replicate_id),
            "phase": am.PHASES[part], "protocol_id": am.PROTOCOL_ID, "measurement_card_id": card_id,
            "model_id": model["model_id"], "transport": "direct-api", "api_protocol": spec["api_protocol"],
            "shard": shard, "lane": lane, "prompt_sha256": v1.sha256_bytes(item.prompt.encode("utf-8")),
            "raw_prompt": item.prompt, "raw_response": "", "temperature_sent": spec["temperature"],
            "reasoning_effort_sent": am.EFFORT, "seed_sent": None, "max_tokens": cap, "started_at": pr.base.now()}
        start = time.monotonic()
        if pause.is_set():
            row.update({"status": "request_error", "finish_reason": "error", "outcome": "technical",
                        "error_type": "halted_paused", "fatal": True, "latency_s": 0.0, "finished_at": pr.base.now()})
            return row
        try:
            response = client.chat.completions.create(
                model=model["model_id"],
                messages=[{"role": "system", "content": spec["system_prompt"]}, {"role": "user", "content": item.prompt}],
                max_completion_tokens=cap, temperature=spec["temperature"], stream=False,
                extra_headers={header: session_id(part, item.run_key)})
            if not response.choices:
                raise ValueError("no_choices")
            choice, usage = response.choices[0], response.usage
            detail = getattr(usage, "completion_tokens_details", None)
            prompt_detail = getattr(usage, "prompt_tokens_details", None)
            finish = str(choice.finish_reason or "unknown")
            tools = getattr(choice.message, "tool_calls", None) or []
            row.update({
                "raw_response": choice.message.content or "", "finish_reason": finish,
                "response_model_id": response.model, "request_id": response.id,
                "prompt_tokens": getattr(usage, "prompt_tokens", None),
                "completion_tokens": getattr(usage, "completion_tokens", None),
                "total_tokens": getattr(usage, "total_tokens", None),
                "reasoning_tokens": getattr(detail, "reasoning_tokens", None),
                "cached_prompt_tokens": getattr(prompt_detail, "cached_tokens", None), "tool_call_n": len(tools),
                "outcome": "complete" if finish == "stop" else "answer_cap" if finish == "length" else finish,
                "status": "complete" if finish in rwm.COMPLETE_FINISHES and not tools else "request_error"})
            drift = pin.check(response.model) if row["status"] == "complete" else None
            if row["status"] == "complete" and model.get("expected_response_model") \
                    and response.model != model["expected_response_model"]:
                drift = drift or "model_identity_drift"
            if drift:
                row.update({"status": "request_error", "error_type": drift, "fatal": True})
            elif row["status"] != "complete":
                row.update({"error_type": "unexpected_finish_or_tool_call", "fatal": bool(tools)})
        except Exception as exc:  # noqa: BLE001 - never serialize SDK messages: they can echo upstream data
            status = getattr(exc, "status_code", None)
            body = getattr(exc, "body", None)
            text = json.dumps(body, ensure_ascii=False) if isinstance(body, (dict, list)) else str(body or "")
            code = refusal_code(status, text)
            relay_code = error_fields(text)[0]
            row.update({"status": "request_error", "finish_reason": "error", "error_type": type(exc).__name__,
                        "http_status": status, "outcome": "technical", "fatal": status in HALTING_STATUSES})
            if code:
                row.update({"status": "complete", "outcome": "refused", "error_type": f"refused:{code}", "fatal": True,
                            "refused_request": 1})
            elif relay_code in (REFUSED_PAUSED, REFUSED_EFFORT):
                row.update({"error_type": "halted_paused" if relay_code == REFUSED_PAUSED else REFUSED_EFFORT,
                            "fatal": True})
            elif status == 400:
                row.update({"error_type": "provider_400", "fatal": bad.add(item.run_key)})
        row.update({"latency_s": round(time.monotonic() - start, 4), "finished_at": pr.base.now()})
        if row["status"] == "complete":
            guard.add(dp.reported_tokens(row))
        elif not row.get("fatal"):
            row["retry_wait_seconds"] = 30 if (row.get("http_status") or 0) >= 500 else 5
        outage.record(row)
        return row

    return request


class ItemLocks:
    """At most one attempt per item (dataset:item_id) in flight."""

    def __init__(self) -> None:
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()

    def get(self, key: str) -> threading.Lock:
        with self._guard:
            return self._locks.setdefault(key, threading.Lock())


def make_request(part: str, card_id: str, guard: pr.BudgetGuard, outage: pr.OutageGuard, max_in_flight: int,
                 bad: rlm.BadRequests, direct: Any, pause: PauseState):
    """The engine's request function: the item's lock, one gate over all paths, the pause and the shared guards, then
    the arm's path. The item lock is taken before the gate, so a lane waiting for its item holds no slot."""
    gate = threading.BoundedSemaphore(max_in_flight)
    halt = threading.Event()
    locks = ItemLocks()

    def request(context: AttemptContext, item: v1.EvalItem, shard: int, lane: int) -> dict[str, Any]:
        arm = dp.arm_of_replicate(item.replicate_id)
        with locks.get(f"{item.dataset_id}:{item.item_id}"):
            with gate:  # waiting here is not part of the measured time
                for blocked, error_type in ((pause.is_set(), "halted_paused"), (guard.exhausted(), "budget_cap"),
                                            (outage.tripped(), "endpoint_unresponsive"),
                                            (halt.is_set(), "halted_before_send")):
                    if blocked:
                        halt.set()
                        return blocked_row(item, context, arm, shard, lane, error_type)
                if harness_of(arm) == "direct":
                    row = {**identity_row(item, context, arm, shard, lane), **direct(context.client, item, shard, lane)}
                    if row.get("fatal"):
                        halt.set()
                    return row  # the direct request has already counted tokens and outages
                row = identity_row(item, context, arm, shard, lane)
                row["started_at"] = pr.base.now()
                result, verdict, attempt_dir, stalls = run_agent(context, item, arm)
            verdict = muse_verdict(verdict, result["records"], item.run_key, bad)
            refused_request = verdict.pop("refused_request", None)
            row = rl2.finish_agent_row(row, result, verdict, attempt_dir, context.output)
            row.update({**rlm.usage_details(result["records"]), "stalls": stalls, "refused_request": refused_request})
            if row["status"] == "complete":
                guard.add(dp.reported_tokens(row))
            elif not row["fatal"]:
                row["retry_wait_seconds"] = 30 if row["error_type"] == "upstream_5xx" else 5
            outage.record(row)
            if row["fatal"]:
                halt.set()
            return row

    return request


# ---------------------------------------------------------------- scoring and cost

def prices() -> dict[str, float]:
    """Muse's OpenCode Go prices (USD per million tokens) from the model registry."""
    profile = v2.load_profiles()["muse-spark-1-3-contributor"]
    return {"input": float(profile["input_price_usd_per_million"]),
            "cached_input": float(profile["cached_input_price_usd_per_million"]),
            "output": float(profile["output_price_usd_per_million"])}


CARRIED = ("part", "harness", "corpus", "outcome", "attempt_dir", "requests", "requests_forwarded", "tool_calls",
           "stalls", "reasoning_tokens", "cached_prompt_tokens", "max_completion_tokens_used", "reasoning_effort_sent",
           "refused_request", "error_type")


def score_callback(part: str, card_id: str):
    def score(output: Path, manifest: dict[str, Any], rebuilt: dict[str, Any], rows: dict[str, Any],
              meta: dict[str, Any]) -> None:
        scored, summaries = dp.score_arm_rows(manifest, rows, rebuilt)
        final = []
        for row in scored:
            source = rows.get(dp.run_key(row)) or {}
            row.update({key: source.get(key) for key in CARRIED})
            if part == "reading":
                row["passage"] = manifest["passage_of"].get(f"{row['dataset_id']}:{row['item_id']}")
            final.append(rl2.rescore(row))
        v1.write_jsonl_atomic(output / "scores.jsonl", final)
        outcomes = Counter((str(row.get("arm")), str(row.get("outcome"))) for row in rows.values())
        by_arm: dict[str, dict[str, Any]] = {}
        if part == "reading":
            for arm in am.READING_ARMS:
                subset = [row for row in final if row.get("arm") == arm]
                if subset:
                    by_arm[arm] = {"n": len(subset), **{f"{metric}_points": round(
                        100 * sum(float(r.get(metric) or 0) for r in subset) / len(subset), 2)
                        for metric in ("token_recall", "token_f1")}}
        pr.base.atomic_json(output / "summary.json", {
            "protocol_id": am.PROTOCOL_ID, "phase": am.PHASES[part], "measurement_card_id": card_id,
            "model_id": pr.base.MODEL, "reasoning_effort": am.EFFORT, "manifest_sha256": manifest["manifest_sha256"],
            "condition_sha256": meta["condition_sha256"], "generated_at": pr.base.now(),
            "expected_n": len(manifest["items"]),
            "by_part_arm": rl2.summarize(final) if part == "legal" else by_arm,
            "arms": {arm: list(by_dataset.values()) for arm, by_dataset in summaries.items()},
            "outcomes": {f"{arm}:{outcome}": count for (arm, outcome), count in sorted(outcomes.items())},
            "refused": sorted(key for key, row in rows.items() if row.get("outcome") == "refused"),
            "stalls": sum(int(row.get("stalls") or 0) for row in rows.values()),
            "cost_usd": rlm.cost_usd(list(rows.values()), prices()),
            "cost_basis": "estimate: reported uncached prompt, cached prompt and completion tokens at OpenCode Go's "
                          "listed Muse prices (model registry); the provider's own meter is authoritative",
        })
    return score


# ---------------------------------------------------------------- registration, amendments, gates and condition

def load_registration(path: Path = am.REGISTRATION_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def amendments(registration: dict[str, Any], rule: str) -> list[dict[str, Any]]:
    return [a for a in registration.get("amendments") or [] if isinstance(a, dict) and a.get("rule") == rule]


def budget_tokens(protocol: dict[str, Any], registration: dict[str, Any], part: str) -> int | None:
    """The part's protocol budget, or the last registered `budget_tokens` amendment for the part (never lower)."""
    budget = protocol["parts"][part].get("budget_tokens")
    if not isinstance(budget, int):
        return None
    for amendment in amendments(registration, "budget_tokens"):
        if amendment.get("part") == part:
            value = amendment.get("budget_tokens")
            if not isinstance(value, int) or value < budget:
                raise _fail(f"budget amendment {amendment.get('id')} must raise the {part} budget")
            budget = value
    return budget


def held_out(registration: dict[str, Any], part: str) -> set[str]:
    """Item keys the owner's amendments hold out of the part's remaining sends (design §5)."""
    out: set[str] = set()
    for amendment in amendments(registration, "hold_out"):
        if amendment.get("part") in (part, "both"):
            out.update(str(key) for key in amendment.get("item_keys") or [])
    return out


def held_out_attempts(registration: dict[str, Any], part: str) -> set[str]:
    """Run keys the owner's amendments hold out of the part's remaining sends (rule `hold_out_attempts`, amendment A2:
    one arm of one item rather than the whole item)."""
    out: set[str] = set()
    for amendment in amendments(registration, "hold_out_attempts"):
        if amendment.get("part") in (part, "both"):
            out.update(str(key) for key in amendment.get("run_keys") or [])
    return out


def hash_keys(manifest: dict[str, Any]) -> list[str]:
    return sorted(key for key in manifest if key.endswith("sha256"))


def smoke_problems(protocol: dict[str, Any], root: Path = ROOT) -> list[str]:
    reports = protocol["smoke"].get("reports") or []
    if not reports:
        return ["no smoke report is registered"]
    problems = []
    for spec in reports:
        path = root / spec["path"]
        if not path.is_file() or v1.sha256_file(path) != spec["sha256"]:
            problems.append(f"smoke report {path} is missing or differs from its registered SHA-256")
            continue
        report = json.loads(path.read_text(encoding="utf-8"))
        if report.get("stopped_by_refusal"):
            problems.append("the smoke test stopped on a refusal")
        for row in report.get("attempts") or []:
            if row.get("status") != "complete" or row.get("system_prompt_matches") is False:
                problems.append(f"smoke {row.get('segment')} {row.get('id')} {row.get('arm')}: status "
                                f"{row.get('status')}, system prompt match {row.get('system_prompt_matches')}")
    return problems


def pins_set(protocol: dict[str, Any]) -> bool:
    harnesses = protocol["harnesses"]
    return bool(protocol["model"].get("expected_response_model") and harnesses.get("omps_prompt_sha256")
                and all(harnesses["pins"].values()))


def order_ok(part: str, registration: dict[str, Any]) -> tuple[bool, str]:
    if part == "legal":
        return True, "the legal part runs first"
    run = OUTPUT_ROOT / PROFILE_IDS["legal"] / "run.json"
    status = json.loads(run.read_text(encoding="utf-8")).get("status") if run.is_file() else None
    allowed = bool(amendments(registration, "reading_before_legal_final"))
    return status == "complete" or allowed, f"legal run status {status}; amendment allowing it: {allowed}"


def evaluate_gates(part: str, protocol: dict[str, Any], manifest: dict[str, Any], registration: dict[str, Any],
                   route_problems: list[str], problems: list[str]) -> list[pr.Gate]:
    text = pr.MEASUREMENT_CARD.read_text(encoding="utf-8")
    card_id = registration.get("card_id")
    heading = bool(card_id) and re.search(rf"^#{{2,3}} {re.escape(str(card_id))}\b", text, re.MULTILINE) is not None
    card_file = registration.get("card_file")
    frozen = (registration.get("frozen") or {}).get(part) or {}
    differing = [name for name in hash_keys(manifest) if frozen.get(name) != manifest.get(name)]
    smoke = smoke_problems(protocol)
    budget = budget_tokens(protocol, registration, part)
    order, order_detail = order_ok(part, registration)
    return [
        pr.Gate("card_registered", heading, f"{card_id or 'no card id assigned'} heading in measurement_card.md"),
        pr.Gate("detail_card", bool(card_file) and (ROOT / str(card_file)).is_file(), str(card_file or "none")),
        pr.Gate("frozen_hashes", bool(frozen) and not differing,
                "all match" if frozen and not differing else f"differ: {differing[:6]}"),
        pr.Gate("endpoint_identity", not route_problems, "; ".join(route_problems) or
                f"{protocol['model']['endpoint_root']} {protocol['model']['model_id']}"),
        pr.Gate("budget_set", isinstance(budget, int), f"{part} budget_tokens {budget}"),
        pr.Gate("smoke_passed", not smoke, "; ".join(smoke[:3]) or "every registered smoke attempt completed"),
        pr.Gate("pins_set", pins_set(protocol), "response model, OMPS prompt and the three system-prompt pins"),
        pr.Gate("not_paused", not PAUSE_PATH.exists(), f"{PAUSE_PATH} is absent" if not PAUSE_PATH.exists()
                else f"{PAUSE_PATH} exists: an amendment must resolve the pause first"),
        pr.Gate("part_order", order, order_detail),
        pr.Gate("harness_and_folders", not problems, "; ".join(problems) or "pins, folders and manifest match"),
    ]


def build_condition(part: str, protocol: dict[str, Any], protocols: dict[str, dict[str, Any]],
                    manifest: dict[str, Any], registration: dict[str, Any], endpoint: str) -> dict[str, Any]:
    modules = {"agent_muse": am, "legal_agent": la, "legal_agent_draws": ld, "legal_agent_mimo": lm,
               "legal_agent_omp_prompt": lp, "legal_agent_v2": l2, "reading_agent": ra, "wrapper": dp, "engine": pr,
               "proxy": px, "trajectory": ot, "mc112_runner": rla, "mc113_runner": rlo, "mc114_runner": rl2,
               "mc115_runner": rld, "mc116_runner": rlm, "mc117_runner": rlp, "mc118_runner": rra, "reading_v3": v3}
    return {
        "protocol_id": am.PROTOCOL_ID, "protocol_version": 1, "phase": am.PHASES[part], "part": part,
        "measurement_card_id": registration["card_id"], "measurement_card_hash": v1.sha256_file(pr.MEASUREMENT_CARD),
        "card_sha256": v1.sha256_file(ROOT / registration["card_file"]),
        **{name: manifest[name] for name in hash_keys(manifest)},
        "arm_counts": manifest["arm_counts"], "dataset_counts": manifest["dataset_counts"],
        "operational": protocol["operational"], "budget_tokens": budget_tokens(protocol, registration, part),
        "model": protocol["model"], "profile_id": PROFILE_IDS[part], "relay": protocol["relay"],
        "refusal_guard": protocol["refusal_guard"], "direct": protocol["direct"],
        "harnesses": {name: {"harness": spec["harness"], "proxy": spec["proxy"]} for name, spec in protocols.items()},
        "workdir": protocol["parts"][part]["workdir"], "pin_hashing": protocol["harnesses"]["pin_hashing"],
        "endpoint_host": urlsplit(endpoint).hostname, "base_url_sha256": v1.sha256_bytes(endpoint.encode()),
        "scorer_sha256": v1.sha256_file(Path(__file__).resolve().parent / "score_vi_multimodel.py"),
        **{f"{name}_sha256": v1.sha256_file(Path(str(module.__file__))) for name, module in modules.items()},
        "relay_sha256": v1.sha256_file(rla.RELAY), "runner_sha256": v1.sha256_file(Path(__file__)),
    }


# ---------------------------------------------------------------- the harnesses and folders of a part

def setup_part(protocol: dict[str, Any], part: str, *, with_omps: bool = True
               ) -> tuple[dict[str, dict[str, Any]], dict[str, Any], list[str]]:
    """Set the process's work directory and kernel-blind pin hashing for the part; return its specifications, the
    pinned harness installs and what differs from the pins."""
    rra.set_workdir(protocol["parts"][part]["workdir"])
    rra.set_kernel_blind_pins()
    protocols = am.harness_protocols(protocol, part, with_omps=with_omps)
    harnesses, problems = {}, []
    harnesses["dsh"], found = rla.check_harness(protocols["dsh"])
    problems += [f"dsh: {p}" for p in found]
    for name in ("OMPF", "OMPS"):
        if name in protocols:
            harnesses[name], found = rlo.check_harness(protocols[name])
            problems += [f"omp ({name}): {p}" for p in found if f"omp (OMPF): {p}" not in problems]
    return protocols, harnesses, problems


def check_docs(protocol: dict[str, Any], part: str, *, rebuild: bool) -> tuple[dict[str, Path], list[str]]:
    if part == "legal":
        return rld.check_folders(am.mimo_protocol(protocol), rebuild=rebuild)
    mc118 = ra.load_protocol(ROOT / protocol["parts"]["reading"]["mc118_protocol"])
    docs, problems = rra.check_folder(mc118, rebuild=rebuild)
    return {"reading": docs}, problems


def proxies_for(protocol: dict[str, Any], protocols: dict[str, dict[str, Any]], upstream: str,
                key: str) -> dict[str, px.ProxyConfig]:
    """MC-112's proxy settings of each specification, forwarding to the relay with OpenCode Go's headers."""
    return {name: rlm.proxy_config(protocol, spec["proxy"], upstream, key) for name, spec in protocols.items()}


# ---------------------------------------------------------------- self-test (offline)

def bodies_received(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [json.loads(r["body_received"]) for r in records if r.get("body_received")]


def first_system(records: list[dict[str, Any]]) -> tuple[str, str | None, str | None]:
    """The first request's system text, its raw SHA-256 and its kernel-blind SHA-256 (the pin hashing)."""
    bodies = bodies_received(records)[:1]
    messages = (bodies[0].get("messages") or []) if bodies else []
    if not messages or messages[0].get("role") != "system":
        return "", None, None
    text = rlo._text(messages[0].get("content"))  # noqa: SLF001 - MC-113's text reader
    return text, v1.sha256_bytes(text.encode("utf-8")), rra.kernel_blind_system_sha256(messages)


def _run_scripted(protocols: dict[str, dict[str, Any]], harnesses: dict[str, Any], arm: str, docs: Path,
                  attempt_dir: Path, task: str, config: px.ProxyConfig) -> tuple[dict[str, Any], dict[str, Any]]:
    key = spec_key(arm)
    spec = protocols[key]
    if arm == "DSHF":
        result = rla.run_sandboxed(harnesses["dsh"], docs, attempt_dir, task, config, 300)
        return result, rla.classify(result)
    rules = dataclasses.replace(rlo.rules_for(spec, task), system_sha256=None)
    result = rlo.run_sandboxed(harnesses[key], docs, attempt_dir, task, config, rules, 300)
    return result, rlo.classify(result)


def selftest(protocol: dict[str, Any], capture: bool) -> bool:
    """Each agent arm of each part end to end against scripted servers through the relay, offline: the harness sends
    no effort field, the server receives `reasoning_effort: "xhigh"`, temperature 1.0 and the 16,000 cap, and the
    attempt completes. It records each arm's first system message (raw and kernel-blind SHA-256). `capture` writes
    dsh's system prompt to the OMPS prompt file (before OMPS can be specified). Then a scripted refusal on request 2
    of a DSHF attempt must make it `refused`, trip the pause, and make the next attempt's first request end locally."""
    with_omps = (ROOT / protocol["harnesses"]["omps_prompt_file"]).is_file() and not capture
    cap = protocol["harnesses"]["cap"]
    smoke = json.loads(rla.SMOKE_PATH.read_text(encoding="utf-8"))
    ok, report = True, {"generated_at": now(), "arms": {}}
    with tempfile.TemporaryDirectory(prefix="mc119-selftest-") as tmp:
        pause = PauseState(Path(tmp) / "PAUSED.json")
        for part in am.PARTS:
            protocols, harnesses, problems = setup_part(protocol, part, with_omps=with_omps)
            if problems:
                raise _fail("; ".join(problems))
            docs = Path(tmp) / part / "docs"
            docs.mkdir(parents=True)
            if part == "legal":
                for name, text in smoke["synthetic_folder"].items():
                    (docs / name).write_text(text, encoding="utf-8")
                by_label = {case[0]: case for case in rl2.selftest_cases(l2.load_prompts(),
                                                                        smoke["questions"][0]["prompt"])}
                cases = []
                for kind in ("mc", "span"):
                    _, _, task, dsh_script, expected = by_label[f"dsh-{kind}"]
                    omp_script = by_label[f"omp-{kind}"][3]
                    for arm in ("DSHF", "OMPF", "OMPS"):
                        if arm == "DSHF" or arm in protocols:
                            cases.append((arm, task, dsh_script if arm == "DSHF" else omp_script, expected))
            else:
                source = ROOT / ra.load_protocol(ROOT / protocol["parts"]["reading"]["mc118_protocol"])["corpus"][
                    "folder"] / "docs"
                file_name = ra.FILE_NAME.format(1)
                shutil.copy(source / file_name, docs / file_name)
                word = next(w for w in (docs / file_name).read_text(encoding="utf-8").split() if len(w) > 4)
                task = ra.agent_task("Câu hỏi kiểm tra?", ra.load_prompts())
                cases = [(arm, task, rra.selftest_steps(harness_of(arm), word, file_name), "Trả lời: Kiểm tra")
                         for arm in ("DSHF", "OMPF", "OMPS") if arm == "DSHF" or arm in protocols]
            for index, (arm, task, script, expected) in enumerate(cases):
                with rlo.ScriptedUpstream(script, model=am.MODEL_ID) as upstream, \
                        EffortRelay(upstream.url, pause, Path(tmp) / "relay_log.jsonl") as relay:
                    config = px.ProxyConfig(upstream=relay.url, api_key="selftest-key", model=am.MODEL_ID,
                                            expected_response_model=am.MODEL_ID, request_cap=30,
                                            extra_headers={"x-opencode-session": "selftest"})
                    result, verdict = _run_scripted(protocols, harnesses, arm, docs, Path(tmp) / part / f"{index}-{arm}",
                                                    task, config)
                    sent = list(upstream.requests)
                harness_effort = sorted({name for body in bodies_received(result["records"]) for name in EFFORT_FIELDS
                                         if name in body})
                efforts = {body.get("reasoning_effort") for body in sent}
                temps = {body.get("temperature") for body in sent}
                caps = {body.get("max_completion_tokens") for body in sent}
                text, raw_sha, blind_sha = first_system(result["records"])
                good = ((verdict["status"], verdict["raw_response"]) == ("complete", expected) and not harness_effort
                        and efforts == {am.EFFORT} and temps == {1.0} and caps == {cap})
                if arm == "OMPS":
                    good &= text.startswith(am.omps_text(protocol))
                if arm != "DSHF":
                    good &= f"--cwd {protocol['parts'][part]['workdir']}" in " ".join(protocols[arm]["harness"]["argv"])
                ok &= good
                report["arms"][f"{part}:{arm}:{index}"] = {"status": verdict["status"], "requests": len(sent),
                                                           "harness_effort": harness_effort,
                                                           "efforts": sorted(map(str, efforts)), "caps": sorted(caps, key=str),
                                                           "system_chars": len(text), "system_sha256": raw_sha,
                                                           "system_kernel_blind_sha256": blind_sha, "pass": good}
                print(f"selftest {part} {arm}: status={verdict['status']} requests={len(sent)} efforts={efforts} "
                      f"temps={temps} caps={caps} harness_effort={harness_effort} system_chars={len(text)} "
                      f"system_sha256={str(raw_sha)[:12]} kernel_blind={str(blind_sha)[:12]} "
                      f"{'PASS' if good else 'FAIL'}", flush=True)
                if capture and part == "legal" and arm == "DSHF" and index == 0:
                    path = ROOT / protocol["harnesses"]["omps_prompt_file"]
                    if path.exists() and path.read_bytes() != text.encode("utf-8"):
                        raise _fail(f"{path} exists with other text; refusing to replace it")
                    path.write_bytes(text.encode("utf-8"))
                    print(f"captured dsh's system prompt -> {path} sha256={raw_sha}")
        ok &= refusal_selftest(protocol, Path(tmp), smoke)
    SELFTEST_ROOT.mkdir(parents=True, exist_ok=True)
    report["pass"] = ok
    _atomic_json(SELFTEST_ROOT / "selftest_report.json", report)
    return ok


def refusal_selftest(protocol: dict[str, Any], tmp: Path, smoke: dict[str, Any]) -> bool:
    """A scripted refusal on request 2 of a DSHF attempt, then an OMPF attempt through the same relay."""
    protocols, harnesses, _ = setup_part(protocol, "legal", with_omps=False)
    docs = tmp / "refusal" / "docs"
    docs.mkdir(parents=True)
    for name, text in smoke["synthetic_folder"].items():
        (docs / name).write_text(text, encoding="utf-8")
    cases = rl2.selftest_cases(l2.load_prompts(), smoke["questions"][0]["prompt"])
    task = cases[0][2]
    pause = PauseState(tmp / "refusal" / "PAUSED.json")
    bad = rlm.BadRequests()
    script = [cases[0][3][0], {"refuse": "content_policy_violation"}, {"text": "Đáp án: B"}]
    with PolicyUpstream(script, model=am.MODEL_ID) as upstream, \
            EffortRelay(upstream.url, pause, tmp / "refusal" / "relay_log.jsonl") as relay:
        config = px.ProxyConfig(upstream=relay.url, api_key="selftest-key", model=am.MODEL_ID,
                                expected_response_model=am.MODEL_ID, request_cap=30,
                                extra_headers={"x-opencode-session": "selftest"})
        result, verdict = _run_scripted(protocols, harnesses, "DSHF", docs, tmp / "refusal" / "dshf", task, config)
        first = muse_verdict(verdict, result["records"], "selftest:refusal", bad)
        sent_before = len(upstream.requests)
        result2, verdict2 = _run_scripted(protocols, harnesses, "OMPF", docs, tmp / "refusal" / "ompf", task, config)
        second = muse_verdict(verdict2, result2["records"], "selftest:after", bad)
        sent_after = len(upstream.requests)
    paused = pause.path.is_file() and json.loads(pause.path.read_text(encoding="utf-8")).get("reason")
    good = (first["outcome"] == "refused" and first["status"] == "complete" and first["fatal"]
            and first.get("refused_request") == 2 and paused == "content_policy_violation"
            and second["error_type"] == "halted_paused" and sent_after == sent_before == 2)
    print(f"selftest refusal: first={first['outcome']}/{first.get('error_type')} request={first.get('refused_request')} "
          f"pause={paused} second={second['error_type']} upstream_requests={sent_before}->{sent_after} "
          f"{'PASS' if good else 'FAIL'}", flush=True)
    return good


# ---------------------------------------------------------------- smoke test (design §6)

def _agent_report(segment: str, qid: str, arm: str, result: dict[str, Any], verdict: dict[str, Any], stalls: int,
                  expected_pin: str | None, extra: dict[str, Any]) -> tuple[dict[str, Any], str]:
    seen = px.attempt_outcome(result["records"])
    received = bodies_received(result["records"])
    text, raw_sha, blind_sha = first_system(result["records"])
    pin_value = raw_sha if arm == "DSHF" else blind_sha
    return {"segment": segment, "id": qid, "arm": arm, "status": verdict["status"], "outcome": verdict["outcome"],
            "error_type": verdict["error_type"], "final_text": verdict["raw_response"], "wall_s": result["wall_s"],
            "requests": seen["requests"], "proxy_outcomes": seen["outcomes"], "stalls": stalls,
            "http_statuses": sorted({str(r.get("status")) for r in result["records"]}),
            "error_codes": sorted({error_fields(str(r.get("error_body")))[0] for r in result["records"]
                                   if r.get("error_body")}),
            "tool_calls": rla.tool_counts(result["records"]), "system_chars": len(text),
            "system_sha256": raw_sha, "system_kernel_blind_sha256": blind_sha,
            "system_prompt_matches": (pin_value == expected_pin) if expected_pin else None,
            "body_keys": sorted({key for body in received for key in body}),
            "harness_effort": sorted({name for body in received for name in EFFORT_FIELDS if name in body}),
            "response_models": seen["response_models"], "prompt_tokens": seen["prompt_tokens"],
            "completion_tokens": seen["completion_tokens"], "total_tokens": seen["total_tokens"],
            **rlm.usage_details(result["records"]), **extra}, text


def _direct_report(segment: str, qid: str, arm: str, row: dict[str, Any]) -> dict[str, Any]:
    return {"segment": segment, "id": qid, "arm": arm, "status": row["status"], "outcome": row.get("outcome"),
            "error_type": row.get("error_type"), "http_status": row.get("http_status"),
            "final_text": row.get("raw_response"), "wall_s": row.get("latency_s"),
            "finish_reason": row.get("finish_reason"), "response_models": [row.get("response_model_id")],
            "prompt_tokens": row.get("prompt_tokens"), "completion_tokens": row.get("completion_tokens"),
            "total_tokens": row.get("total_tokens"), "reasoning_tokens": row.get("reasoning_tokens"),
            "cached_prompt_tokens": row.get("cached_prompt_tokens"),
            "max_completion_tokens_used": row.get("completion_tokens"), "reasoning_effort_sent": am.EFFORT}


def smoke_test(protocol: dict[str, Any], endpoint: str, key: str, docs_by_part: dict[str, dict[str, Path]]) -> Path:
    """Design §6, one attempt at a time; the first refusal stops the test (the pause file is written by the relay)."""
    from openai import OpenAI

    out = SMOKE_ROOT / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True)
    pause = PauseState()
    header = protocol["model"]["session_header"]
    pins = protocol["harnesses"]["pins"]
    expected = {"DSHF": pins["dsh_system_sha256"], "OMPF": pins["ompf_system_sha256"],
                "OMPS": pins["omps_system_sha256"]}
    bad = rlm.BadRequests()
    guard, outage = pr.BudgetGuard(10**12, 0), pr.OutageGuard(10**6)
    attempts: list[dict[str, Any]] = []
    systems: dict[str, dict[str, str]] = {}
    stopped = False
    with EffortRelay(endpoint, pause, out / "relay_log.jsonl", timeout=protocol["relay"]["timeout_seconds"],
                     session_header=header) as relay, \
            OpenAI(base_url=relay.url, api_key=key, timeout=protocol["direct"]["timeout_seconds"],
                   max_retries=protocol["direct"]["sdk_retries"],
                   default_headers=dict(protocol["model"]["extra_headers"])) as client:
        for part in am.PARTS:
            protocols, harnesses, problems = setup_part(protocol, part)
            if problems:
                raise _fail("; ".join(problems))
            proxies = proxies_for(protocol, protocols, relay.url, key)
            direct = make_direct(protocol, part, f"{CARD_ID}-smoke", guard, outage,
                                 rwm.ModelPin(protocol["model"]["model_identity"]), bad, pause)
            for segment, qid, arm, task, docs, extra_fn in smoke_plan(protocol, part, docs_by_part[part]):
                if pause.is_set():
                    stopped = True
                    break
                run_key = f"smoke:{segment}:{qid}:{arm}"
                if harness_of(arm) == "direct":
                    item = v1.EvalItem(dataset_id="smoke", source_dataset="smoke", item_id=qid, replicate_id=f"{arm}-r1",
                                       task="multiple_choice" if arm == "B" else "reading", stratum="smoke",
                                       question="", passage_id="", prompt=task, gold_answer="")
                    attempts.append(_direct_report(segment, qid, arm, direct(client, item, 0, 0)))
                    continue
                if docs is None:
                    raise _fail(f"smoke {segment} {qid} {arm} has no folder")
                spec = protocols[spec_key(arm)]
                config = rlm.with_session(proxies[spec_key(arm)], header, session_id(part, run_key, 1))
                if arm == "DSHF":
                    result = rla.run_sandboxed(harnesses["dsh"], docs, out / f"{segment}-{qid}-{arm}", task, config,
                                               spec["proxy"]["wall_clock_seconds"])
                    stalls, verdict = rlp.mark_stalls(result["records"]), rla.classify(result)
                else:
                    rules = dataclasses.replace(rlo.rules_for(spec, task), system_sha256=None)
                    result = rlo.run_sandboxed(harnesses[spec_key(arm)], docs, out / f"{segment}-{qid}-{arm}", task,
                                               config, rules, spec["proxy"]["wall_clock_seconds"])
                    stalls, verdict = rlp.mark_stalls(result["records"]), rlo.classify(result)
                verdict = muse_verdict(verdict, result["records"], run_key, bad)
                verdict.pop("refused_request", None)
                row, text = _agent_report(segment, qid, arm, result, verdict, stalls, expected.get(arm),
                                          extra_fn(arm, result["records"]))
                attempts.append(row)
                if text:
                    systems.setdefault(f"{part}-{arm}", {})[str(row["system_sha256"])] = text
            if stopped:
                break
    for name, texts in systems.items():
        for digest, text in texts.items():
            (out / f"system_{name}_{digest[:12]}.txt").write_text(text, encoding="utf-8")
    report = {"card": CARD_ID, "generated_at": now(), "reasoning_effort": am.EFFORT, "attempts": attempts,
              "stopped_by_refusal": stopped or pause.is_set(),
              "pause": json.loads(PAUSE_PATH.read_text(encoding="utf-8")) if PAUSE_PATH.is_file() else None,
              "relay": {"requests": len(relay.records),
                        "outcomes": dict(Counter(str(r.get("outcome")) for r in relay.records)),
                        "effort_added": sorted({str(r.get("effort_added")) for r in relay.records}),
                        "harness_effort": sorted({name for r in relay.records for name in r.get("harness_effort") or []})},
              "systems": {name: sorted(texts) for name, texts in systems.items()}}
    (out / "smoke_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def provision_fields(question: dict[str, Any]):
    """The extra smoke fields of a legal question or probe: whether each provision was reached (MC-112's hits)."""
    def extra(arm: str, records: list[dict[str, Any]]) -> dict[str, Any]:
        observations = la.model_observations(records) if arm == "DSHF" else ot.omp_observations(records)
        out: dict[str, Any] = {"hits": la.provision_hits(observations, question.get("provisions") or [])}
        if question.get("topic"):
            out["topic"] = question["topic"]
        return out
    return extra


def smoke_plan(protocol: dict[str, Any], part: str, docs: dict[str, Path]):
    """(segment, id, arm, task, docs directory, extra-fields function of (arm, records)) in send order for the part."""
    def none(arm: str, records: list[dict[str, Any]]) -> dict[str, Any]:
        return {}

    if part == "legal":
        prompts = l2.load_prompts()
        for question, corpus in rld.load_smoke({"smoke": {"questions": protocol["smoke"]["legal_questions"]}}):
            task = rld.smoke_task(question, prompts)
            for arm in ("DSHF", "OMPF", "OMPS"):
                yield "legal", question["id"], arm, task, docs[corpus], provision_fields(question)
            span = question.get("kind") == "span"
            yield ("legal", question["id"], "C" if span else "B",
                   l2.closed_book_prompt(question["question"], prompts) if span else question["prompt"], None, none)
        path = ROOT / protocol["smoke"]["probes"]
        am._sha_checked(path, protocol["smoke"]["probes_sha256"], "smoke probes")  # noqa: SLF001
        for probe in json.loads(path.read_text(encoding="utf-8"))["questions"]:
            task = rld.smoke_task(probe, prompts)
            for arm in ("DSHF", "OMPF"):
                yield "probe", probe["id"], arm, task, docs[probe["corpus"]], provision_fields(probe)
        return
    mc118 = ra.load_protocol(ROOT / protocol["parts"]["reading"]["mc118_protocol"])
    prompts = ra.load_prompts()
    for question, passage in rra.smoke_items(mc118):
        def seen(arm: str, records: list[dict[str, Any]], text: str = passage) -> dict[str, Any]:
            return {"passage_read": rra.passage_read(records, text)}
        for arm in am.READING_ARMS:
            if arm in ra.AGENT_ARMS:
                yield "reading", question["id"], arm, ra.agent_task(question["question"], prompts), docs["reading"], seen
            elif arm == "C":
                yield "reading", question["id"], arm, ra.l2.closed_book_prompt(question["question"], prompts), None, none
            else:
                yield "reading", question["id"], arm, v1.build_reading_prompt(passage, question["question"]), None, none


# ---------------------------------------------------------------- the pause

def clear_pause(registration: dict[str, Any], amendment_id: str) -> Path:
    """Move the pause file aside when a registered amendment resolves it (its `pause_at` equals the file's `at`)."""
    if not PAUSE_PATH.is_file():
        raise _fail(f"{PAUSE_PATH} does not exist")
    pause = json.loads(PAUSE_PATH.read_text(encoding="utf-8"))
    match = [a for a in registration.get("amendments") or [] if isinstance(a, dict) and a.get("id") == amendment_id
             and a.get("pause_at") == pause.get("at")]
    if len(match) != 1:
        raise _fail(f"no registered amendment {amendment_id!r} with pause_at {pause.get('at')!r}")
    PAUSE_ARCHIVE.mkdir(parents=True, exist_ok=True)
    target = PAUSE_ARCHIVE / f"PAUSED-{str(pause.get('at')).replace(':', '')}.json"
    PAUSE_PATH.replace(target)
    return target


# ---------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    from openai import OpenAI

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part", choices=am.PARTS, help="the part to preflight or run")
    ap.add_argument("--execute", action="store_true", help="send requests (otherwise offline preflight only)")
    ap.add_argument("--resume", action="store_true", help="re-run only attempts with technical failures")
    ap.add_argument("--selftest", action="store_true", help="every agent arm against scripted servers, offline")
    ap.add_argument("--capture", action="store_true", help="with --selftest: write dsh's system prompt (OMPS file)")
    ap.add_argument("--smoke", action="store_true", help="with --execute: the smoke test of design §6")
    ap.add_argument("--clear-pause", action="store_true", help="move the pause file aside under an amendment")
    ap.add_argument("--amendment", default="", help="with --clear-pause: the registered amendment id")
    ap.add_argument("--no-rebuild", action="store_true", help="preflight and smoke only: skip the corpus rebuilds")
    ap.add_argument("--note", default="", help="free text recorded with this launch")
    args = ap.parse_args(argv)
    protocol = am.load_protocol()
    if args.clear_pause:
        print(f"pause moved -> {clear_pause(load_registration(), args.amendment)}")
        return 0
    if args.selftest:
        return 0 if selftest(protocol, args.capture) else 1
    if args.resume and not args.execute:
        ap.error("--resume requires --execute")
    if args.smoke:
        if not args.execute:
            ap.error("--smoke requires --execute")
        if PAUSE_PATH.exists():
            raise _fail(f"{PAUSE_PATH} exists: an amendment must resolve the pause before any request")
        docs_by_part, problems = {}, []
        for part in am.PARTS:
            _, _, found = setup_part(protocol, part)
            docs_by_part[part], folder_problems = check_docs(protocol, part, rebuild=not args.no_rebuild)
            problems += found + folder_problems
        endpoint, key, route_problems = rlm.mimo_route(protocol)
        if problems or route_problems:
            raise _fail("the smoke test needs the pinned harnesses, the folders and the route: "
                        + "; ".join(problems + route_problems))
        out = smoke_test(protocol, endpoint, key, docs_by_part)
        print(f"smoke test -> {out / 'smoke_report.json'}")
        return 0
    if not args.part:
        ap.error("--part is required for the preflight and the run")
    if args.no_rebuild and args.execute:
        ap.error("--no-rebuild is for the preflight and the smoke test only")
    part = args.part
    protocols, harnesses, problems = setup_part(protocol, part)
    docs, folder_problems = check_docs(protocol, part, rebuild=not args.no_rebuild)
    problems += folder_problems
    manifest, rebuilt = am.build_manifest(part, protocol)
    path = am.MANIFEST_PATHS[part]
    if not path.is_file():
        problems.append(f"{path.name} is not frozen yet")
    elif am.load_frozen_manifest(part) != manifest:
        problems.append(f"the rebuilt manifest differs from {path.name}")
    dp.verify_manifest_rows(manifest, rebuilt)
    registration = load_registration()
    endpoint, key, route_problems = rlm.mimo_route(protocol) if args.execute else ("", "", [])
    gates = evaluate_gates(part, protocol, manifest, registration, route_problems, problems)
    print(f"part={part} phase={am.PHASES[part]} items={manifest['item_count']} attempts={manifest['n']} "
          f"arms={manifest['arm_counts']} manifest_sha256={manifest['manifest_sha256']}")
    print("gates: " + " ".join(f"{gate.name}={'PASS' if gate.ok else 'FAIL'}" for gate in gates))
    for gate in gates:
        if not gate.ok:
            print(f"  - {gate.name}: {gate.detail}")
    if not args.execute:
        print(f"preflight done part={part} attempts={manifest['n']} endpoint_calls=0 "
              "(the route is resolved only with --execute)", flush=True)
        return 0
    failed = [gate for gate in gates if not gate.ok]
    if failed:
        raise _fail("execution gates failed: " + "; ".join(f"{g.name} ({g.detail})" for g in failed))
    operational, direct_spec = protocol["operational"], protocol["direct"]
    card_id = str(registration["card_id"])
    output = OUTPUT_ROOT / PROFILE_IDS[part]
    resume = bool(args.resume) and (output / "condition.json").is_file()
    condition = pr.reconcile_resume(output, build_condition(part, protocol, protocols, manifest, registration,
                                                            endpoint), resume)
    guard = pr.BudgetGuard(int(budget_tokens(protocol, registration, part) or 0), pr.existing_usage(output))
    outage = pr.OutageGuard(operational["stop_after_timeouts"])
    bad = rlm.BadRequests()
    pause = PauseState()
    pr.base.MODEL, pr.base.PROFILE, pr.base.PROTOCOL, pr.base.CARD_ID = (
        protocol["model"]["model_id"], PROFILE_IDS[part], am.PROTOCOL_ID, card_id)
    direct = make_direct(protocol, part, card_id, guard, outage, rwm.ModelPin(protocol["model"]["model_identity"]),
                         bad, pause)
    pr.base.request = make_request(part, card_id, guard, outage, operational["max_in_flight"], bad, direct, pause)
    output.mkdir(parents=True, exist_ok=True)
    skipped, skipped_attempts = held_out(registration, part), held_out_attempts(registration, part)
    items = [item for item in dp.verify_manifest_rows(manifest, rebuilt)
             if f"{item.dataset_id}:{item.item_id}" not in skipped and item.run_key not in skipped_attempts]
    with (output / "operator_events.jsonl").open("a", encoding="utf-8") as ledger:
        ledger.write(json.dumps({"at": pr.base.now(), "resume": resume, "runner_sha256": v1.sha256_file(Path(__file__)),
                                 "operational": operational, "held_out_items": sorted(skipped),
                                 "held_out_attempts": sorted(skipped_attempts),
                                 "attempts_to_send": len(items), "note": args.note}, ensure_ascii=False) + "\n")
    with EffortRelay(endpoint, pause, output / "relay_log.jsonl", timeout=protocol["relay"]["timeout_seconds"],
                     session_header=protocol["model"]["session_header"]) as relay, \
            OpenAI(base_url=relay.url, api_key=key, timeout=direct_spec["timeout_seconds"],
                   max_retries=direct_spec["sdk_retries"], default_headers=dict(protocol["model"]["extra_headers"])
                   ) as client:
        context = AttemptContext(part=part, harnesses=harnesses, protocols=protocols, docs=docs,
                                 corpus_of=manifest.get("corpus_of") or {}, output=output,
                                 proxies=proxies_for(protocol, protocols, relay.url, key),
                                 session_header=protocol["model"]["session_header"], profile_id=PROFILE_IDS[part],
                                 card_id=card_id, model_id=protocol["model"]["model_id"],
                                 passage_of=manifest.get("passage_of") or {}, client=client)
        # the engine hands `context` to the request function as its client, as in MC-114's to MC-118's runners
        pr.base.execute(output, manifest, rebuilt, items, condition, context,  # pyright: ignore[reportArgumentType]
                        resume, score_callback=score_callback(part, card_id), runner_path=Path(__file__))
    status = json.loads((output / "run.json").read_text(encoding="utf-8"))["status"]
    print(f"status={status} output={output} paused={PAUSE_PATH.exists()}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
