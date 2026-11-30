"""Offline tests of MC-119 (openspec change diagnostic-agent-muse): the protocol and manifests, the effort relay, the
refusal pause, the verdicts, the direct request, the per-item lock and the amendment hooks. No endpoint is called.

From the repo root:  .venv/bin/python -m unittest code_benchmark.test_agent_muse
"""
from __future__ import annotations

import http.client
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
from urllib.parse import urlsplit

from code_benchmark import diagnostic_agent_muse as am
from code_benchmark import diagnostic_legal_agent_mimo as lm
from code_benchmark import fake_chat_upstream as fu
from code_benchmark import run_agent_muse as rm
from code_benchmark import run_diagnostic_prospective as pr
from code_benchmark import run_legal_agent_mimo as rlm
from code_benchmark import run_weakness_map as rwm
from code_benchmark import vi_multimodel as v1

POLICY = json.dumps({"error": {"code": "content_policy_violation",
                               "message": "The prompt triggered our content management policy."}})


def post(url: str, body: dict, headers: dict | None = None) -> tuple[int, bytes]:
    target = urlsplit(url)
    connection = http.client.HTTPConnection(target.hostname, target.port, timeout=30)
    try:
        connection.request("POST", target.path.rstrip("/") + "/chat/completions", body=json.dumps(body).encode(),
                           headers={"Content-Type": "application/json", "Authorization": "Bearer k", **(headers or {})})
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


class TestRefusalCode(unittest.TestCase):
    def test_policy_by_code(self):
        self.assertEqual(rm.refusal_code(400, POLICY), "content_policy_violation")

    def test_policy_by_message_only(self):
        body = json.dumps({"error": {"message": "the prompt triggered our content management policy"}})
        self.assertEqual(rm.refusal_code(400, body), "content_policy")

    def test_unwrapped_sdk_body(self):
        body = json.dumps({"code": "content_policy_violation", "message": "x"})
        self.assertEqual(rm.refusal_code(400, body), "content_policy_violation")

    def test_user_blocked(self):
        body = json.dumps({"error": {"code": "user_blocked",
                                     "message": "Your access has been restricted due to repeated policy violations."}})
        self.assertEqual(rm.refusal_code(403, body), "user_blocked")

    def test_not_refusals(self):
        self.assertIsNone(rm.refusal_code(400, json.dumps({"error": {"message": "bad parameter"}})))
        self.assertIsNone(rm.refusal_code(429, json.dumps({"error": {"code": "rate_limited"}})))
        self.assertIsNone(rm.refusal_code(503, json.dumps({"error": {"code": rm.REFUSED_PAUSED}})))
        self.assertIsNone(rm.refusal_code(200, POLICY))
        self.assertIsNone(rm.refusal_code(403, json.dumps({"error": {"message": "policy violations"}})))


class TestPauseState(unittest.TestCase):
    def test_first_trip_writes_then_later_appends(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "PAUSED.json"
            pause = rm.PauseState(path)
            self.assertFalse(pause.is_set())
            pause.trip({"reason": "content_policy_violation", "session": "s1"})
            pause.trip({"reason": "content_policy_violation", "session": "s2"})
            data = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual((data["reason"], data["session"]), ("content_policy_violation", "s1"))
            self.assertEqual([entry["session"] for entry in data["later"]], ["s2"])
            self.assertTrue(rm.PauseState(path).is_set())  # another process sees the file


class TestEffortRelay(unittest.TestCase):
    def test_adds_effort_and_forwards(self):
        with tempfile.TemporaryDirectory() as tmp:
            pause = rm.PauseState(Path(tmp) / "PAUSED.json")
            with fu.FakeUpstream([{"text": "Đáp án: B"}]) as upstream, \
                    rm.EffortRelay(upstream.url, pause, Path(tmp) / "log.jsonl") as relay:
                status, body = post(relay.url, {"model": am.MODEL_ID, "messages": [], "stream": True},
                                    {"x-opencode-session": "abc"})
                sent = list(upstream.requests)
                headers = list(upstream.headers)
            self.assertEqual(status, 200)
            self.assertIn(b"data:", body)
            self.assertEqual(sent[0]["reasoning_effort"], "xhigh")
            self.assertEqual(headers[0]["authorization"], "Bearer k")
            self.assertEqual(headers[0]["x-opencode-session"], "abc")
            log = [json.loads(line) for line in (Path(tmp) / "log.jsonl").read_text().splitlines()]
            self.assertEqual((log[0]["outcome"], log[0]["effort_added"], log[0]["session"]), ("ok", "xhigh", "abc"))
            self.assertNotIn("messages", json.dumps(log))

    def test_refuses_harness_effort(self):
        with tempfile.TemporaryDirectory() as tmp:
            pause = rm.PauseState(Path(tmp) / "PAUSED.json")
            with fu.FakeUpstream([]) as upstream, rm.EffortRelay(upstream.url, pause, Path(tmp) / "l.jsonl") as relay:
                for field in rm.EFFORT_FIELDS:
                    status, body = post(relay.url, {"model": am.MODEL_ID, "messages": [], field: "low"})
                    self.assertEqual(status, 400)
                    self.assertEqual(json.loads(body)["error"]["code"], rm.REFUSED_EFFORT)
                self.assertEqual(upstream.requests, [])
            self.assertFalse(pause.is_set())

    def test_refusal_trips_pause_and_blocks_next(self):
        with tempfile.TemporaryDirectory() as tmp:
            pause = rm.PauseState(Path(tmp) / "PAUSED.json")
            with rm.PolicyUpstream([{"refuse": "content_policy_violation"}, {"text": "x"}]) as upstream, \
                    rm.EffortRelay(upstream.url, pause, Path(tmp) / "l.jsonl") as relay:
                status, body = post(relay.url, {"model": am.MODEL_ID, "messages": []}, {"x-opencode-session": "s"})
                status2, body2 = post(relay.url, {"model": am.MODEL_ID, "messages": []})
                n = len(upstream.requests)
            self.assertEqual((status, json.loads(body)["error"]["code"]), (400, "content_policy_violation"))
            self.assertEqual((status2, json.loads(body2)["error"]["code"]), (503, rm.REFUSED_PAUSED))
            self.assertEqual(n, 1)
            data = json.loads(pause.path.read_text(encoding="utf-8"))
            self.assertEqual((data["reason"], data["status"], data["session"]), ("content_policy_violation", 400, "s"))

    def test_other_errors_pass_through_without_pause(self):
        with tempfile.TemporaryDirectory() as tmp:
            pause = rm.PauseState(Path(tmp) / "PAUSED.json")
            with fu.FakeUpstream([{"status": 429}]) as upstream, \
                    rm.EffortRelay(upstream.url, pause, Path(tmp) / "l.jsonl") as relay:
                status, _ = post(relay.url, {"model": am.MODEL_ID, "messages": []})
            self.assertEqual(status, 429)
            self.assertFalse(pause.is_set())

    def test_existing_pause_file_blocks_everything(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "PAUSED.json"
            path.write_text("{}", encoding="utf-8")
            with fu.FakeUpstream([]) as upstream, \
                    rm.EffortRelay(upstream.url, rm.PauseState(path), Path(tmp) / "l.jsonl") as relay:
                status, _ = post(relay.url, {"model": am.MODEL_ID, "messages": []})
                self.assertEqual((status, upstream.requests), (503, []))


def verdict(outcome: str = "upstream_4xx") -> dict:
    return {"status": "request_error", "outcome": outcome, "raw_response": "", "error_type": outcome, "fatal": False,
            "final_reason": None, "proxy": {}}


class TestVerdicts(unittest.TestCase):
    def test_refusal_is_terminal_and_fatal(self):
        records = [{"n": 1, "outcome": "ok", "status": 200},
                   {"n": 2, "outcome": "upstream_4xx", "status": 400, "error_body": POLICY}]
        out = rm.muse_verdict(verdict(), records, "k", rlm.BadRequests())
        self.assertEqual((out["status"], out["outcome"], out["fatal"], out["refused_request"]),
                         ("complete", "refused", True, 2))

    def test_paused_and_effort_halt(self):
        for code, expected in ((rm.REFUSED_PAUSED, "halted_paused"), (rm.REFUSED_EFFORT, rm.REFUSED_EFFORT)):
            records = [{"n": 1, "outcome": "upstream_5xx", "status": 503,
                        "error_body": json.dumps({"error": {"code": code}})}]
            out = rm.muse_verdict(verdict("technical"), records, "k", rlm.BadRequests())
            self.assertEqual((out["status"], out["error_type"], out["fatal"]), ("request_error", expected, True))

    def test_rate_limit_falls_back_to_mc116(self):
        records = [{"n": 1, "outcome": "upstream_4xx", "status": 429, "error_body": "{}"}]
        out = rm.muse_verdict(verdict(), records, "k", rlm.BadRequests())
        self.assertEqual((out["outcome"], out["error_type"], out["fatal"]), ("technical", "rate_limited_429", True))


def item(item_id: str = "1", arm: str = "B") -> v1.EvalItem:
    return v1.EvalItem(dataset_id="d", source_dataset="d", item_id=item_id, replicate_id=f"{arm}-r1",
                       task="multiple_choice", stratum="s", question="q", passage_id="", prompt="Câu hỏi?",
                       gold_answer="")


class FakeStatusError(Exception):
    def __init__(self, status: int, body: dict):
        super().__init__("x")
        self.status_code, self.body = status, body


def fake_client(behaviour):
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=behaviour)))


def ok_response(*_, **kwargs):
    usage = SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15,
                            completion_tokens_details=SimpleNamespace(reasoning_tokens=3),
                            prompt_tokens_details=SimpleNamespace(cached_tokens=0))
    message = SimpleNamespace(content="Đáp án: B", tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop")], usage=usage,
                           model=am.MODEL_ID, id="r1")


class TestDirect(unittest.TestCase):
    def setUp(self):
        self.protocol = am.load_protocol()
        self.tmp = tempfile.TemporaryDirectory()
        self.pause = rm.PauseState(Path(self.tmp.name) / "PAUSED.json")

    def tearDown(self):
        self.tmp.cleanup()

    def direct(self):
        return rm.make_direct(self.protocol, "legal", "MC-119", pr.BudgetGuard(10**9, 0), pr.OutageGuard(100),
                              rwm.ModelPin("muse"), rlm.BadRequests(), self.pause)

    def test_complete_row_and_request_shape(self):
        calls = []

        def create(**kwargs):
            calls.append(kwargs)
            return ok_response()
        row = self.direct()(fake_client(create), item(), 0, 0)
        self.assertEqual((row["status"], row["reasoning_effort_sent"], row["raw_response"]),
                         ("complete", "xhigh", "Đáp án: B"))
        self.assertNotIn("reasoning_effort", calls[0])  # the relay adds it
        self.assertEqual((calls[0]["temperature"], calls[0]["max_completion_tokens"]), (1.0, 16000))
        self.assertTrue(calls[0]["extra_headers"]["x-opencode-session"].startswith("vmlu-mc119-l-"))

    def test_refusal_row(self):
        def create(**kwargs):
            raise FakeStatusError(400, {"code": "content_policy_violation", "message": "content management policy"})
        row = self.direct()(fake_client(create), item(), 0, 0)
        self.assertEqual((row["status"], row["outcome"], row["fatal"]), ("complete", "refused", True))

    def test_paused_sends_nothing(self):
        self.pause.trip({"reason": "test"})
        create = mock.Mock(side_effect=AssertionError("must not be called"))
        row = self.direct()(fake_client(create), item(), 0, 0)
        self.assertEqual((row["error_type"], row["fatal"]), ("halted_paused", True))
        create.assert_not_called()


class TestItemLock(unittest.TestCase):
    def test_one_attempt_per_item_in_flight(self):
        active: dict[str, int] = {}
        overlap = []
        lock = threading.Lock()

        def direct(client, it, shard, lane):
            key = it.item_id
            with lock:
                active[key] = active.get(key, 0) + 1
                overlap.append(active[key])
            time.sleep(0.05)
            with lock:
                active[key] -= 1
            return {"status": "complete", "fatal": False}

        with tempfile.TemporaryDirectory() as tmp:
            pause = rm.PauseState(Path(tmp) / "PAUSED.json")
            request = rm.make_request("legal", "MC-119", pr.BudgetGuard(10**9, 0), pr.OutageGuard(100), 4,
                                      rlm.BadRequests(), direct, pause)
            context = rm.AttemptContext(part="legal", harnesses={}, protocols={}, docs={}, corpus_of={},
                                        output=Path(tmp), proxies={}, session_header="x", profile_id="p",
                                        card_id="MC-119", model_id=am.MODEL_ID)
            items = [item(str(i % 2), arm) for i in range(4) for arm in ("B", "C")]
            threads = [threading.Thread(target=request, args=(context, it, 0, 0)) for it in items]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
        self.assertEqual(max(overlap), 1)


class TestAmendments(unittest.TestCase):
    def test_budget_and_held_out(self):
        protocol = {"parts": {"legal": {"budget_tokens": 100}, "reading": {"budget_tokens": None}}}
        registration = {"amendments": [{"id": "a1", "rule": "budget_tokens", "part": "legal", "budget_tokens": 200},
                                       {"id": "a2", "rule": "hold_out", "part": "both", "item_keys": ["d:1"]},
                                       {"id": "a3", "rule": "hold_out", "part": "reading", "item_keys": ["d:2"]}]}
        self.assertEqual(rm.budget_tokens(protocol, registration, "legal"), 200)
        self.assertIsNone(rm.budget_tokens(protocol, registration, "reading"))
        self.assertEqual(rm.held_out(registration, "legal"), {"d:1"})
        self.assertEqual(rm.held_out(registration, "reading"), {"d:1", "d:2"})
        with self.assertRaises(SystemExit):
            rm.budget_tokens(protocol, {"amendments": [{"rule": "budget_tokens", "part": "legal",
                                                        "budget_tokens": 50}]}, "legal")

    def test_held_out_attempts(self):
        registration = {"amendments": [{"id": "A2", "rule": "hold_out_attempts", "part": "reading",
                                        "run_keys": ["d:1:O-r1", "d:1:O-r2"]}]}
        self.assertEqual(rm.held_out_attempts(registration, "reading"), {"d:1:O-r1", "d:1:O-r2"})
        self.assertEqual(rm.held_out_attempts(registration, "legal"), set())
        self.assertEqual(rm.held_out(registration, "reading"), set())

    def test_clear_pause_needs_matching_amendment(self):
        with tempfile.TemporaryDirectory() as tmp:
            pause_path, archive = Path(tmp) / "PAUSED.json", Path(tmp) / "pauses"
            pause_path.write_text(json.dumps({"at": "2026-11-29T10:00:00+00:00"}), encoding="utf-8")
            with mock.patch.object(rm, "PAUSE_PATH", pause_path), mock.patch.object(rm, "PAUSE_ARCHIVE", archive):
                with self.assertRaises(SystemExit):
                    rm.clear_pause({"amendments": [{"id": "x", "pause_at": "other"}]}, "x")
                target = rm.clear_pause({"amendments": [{"id": "x", "pause_at": "2026-11-29T10:00:00+00:00"}]}, "x")
            self.assertTrue(target.is_file())
            self.assertFalse(pause_path.exists())


class TestProtocolAndHarnesses(unittest.TestCase):
    def test_only_the_route_differs_from_mc116(self):
        protocol = am.load_protocol()
        mimo_dsh, mimo_omp = lm.harness_protocols(am.mimo_protocol(protocol))
        for part in am.PARTS:
            specs = am.harness_protocols(protocol, part)
            for name, base in (("dsh", mimo_dsh), ("OMPF", mimo_omp), ("OMPS", mimo_omp)):
                for block in ("harness", "proxy"):
                    changed = {key for key in set(base[block]) | set(specs[name][block])
                               if base[block].get(key) != specs[name][block].get(key)}
                    allowed = {("dsh", "harness"): {"profile", "profile_sha256", "profile_id"},
                               ("dsh", "proxy"): {"expected_response_model"},
                               ("OMPF", "harness"): {"config", "config_sha256", "argv", "invocation",
                                                     "probe_system_prompt_sha256"},
                               ("OMPF", "proxy"): {"expected_response_model", "system_prompt_sha256"}}
                    key = ("OMPF" if name == "OMPS" else name, block)
                    extra = {"system_prompt_file"} if name == "OMPS" and block == "harness" else set()
                    self.assertLessEqual(changed, allowed[key] | extra, f"{part} {name} {block}: {changed}")
                rest = {k: v for k, v in base.items() if k not in ("harness", "proxy")}
                self.assertEqual(rest, {k: v for k, v in specs[name].items() if k not in ("harness", "proxy")})
            argv = " ".join(specs["OMPF"]["harness"]["argv"])
            self.assertIn("--model zengo/muse-spark-1.3-contributor", argv)
            self.assertIn(f"--cwd {protocol['parts'][part]['workdir']}", argv)
            self.assertEqual(specs["OMPS"]["harness"]["argv"][-2:], ["--system-prompt", am.omps_text(protocol)])

    def test_omps_prompt_is_mimos_with_the_model_id_replaced(self):
        protocol = am.load_protocol()
        mimo = (am.ROOT / "data/diagnostic_legal_agent_omp_prompt/dsh_system_prompt_mimo.txt").read_text(encoding="utf-8")
        self.assertEqual(am.omps_text(protocol), mimo.replace("mimo-v2.6-flash", am.MODEL_ID))

    def test_no_step_by_step_prompt(self):
        manifest, rebuilt = am.build_manifest("reading")
        for row in manifest["items"][:200]:
            prompt = rebuilt[f"{row['dataset_id']}:{row['item_id']}:{row['replicate_id']}"].prompt
            self.assertNotIn("từng bước", prompt)


class TestManifests(unittest.TestCase):
    def test_legal_counts_and_order(self):
        manifest, rebuilt = am.build_manifest("legal")
        self.assertEqual((manifest["item_count"], manifest["n"]), (646, 5168))
        self.assertEqual(manifest["arm_counts"], {"B": 492, "C": 800, "DSHF": 1292, "OMPF": 1292, "OMPS": 1292})
        first = [row["replicate_id"] for row in manifest["items"][:8]]
        self.assertEqual(first, ["DSHF-r1", "OMPF-r1", "OMPS-r1", "B-r1", "DSHF-r2", "OMPF-r2", "OMPS-r2", "B-r2"])
        self.assertEqual(len(rebuilt), 5168)
        self.assertNotIn("từng bước", " ".join(item.prompt for item in rebuilt.values()))

    def test_reading_is_mc118(self):
        manifest, _ = am.build_manifest("reading")
        mc118 = json.loads((am.ROOT / "data/diagnostic_reading_agent/manifest_v1.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["items"], mc118["items"])
        self.assertEqual((manifest["item_count"], manifest["n"]), (400, 4000))

    def test_self_hash(self):
        for part in am.PARTS:
            manifest, _ = am.build_manifest(part)
            unhashed = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            self.assertEqual(manifest["manifest_sha256"], v1.sha256_bytes(v1.canonical_json(unhashed)))


if __name__ == "__main__":
    unittest.main()
