"""Offline tests of MC-119's analysis (analyze_agent_muse). The dry runs relabel MiMo's registered score files as
Muse's, only to exercise the code: every within-model test must reproduce MiMo's registered values, and every gap
against MiMo must be zero.

From the repo root:  .venv/bin/python -m unittest code_benchmark.test_analyze_agent_muse
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from code_benchmark import analyze_agent_muse as aam
from code_benchmark import diagnostic_agent_muse as am


def _rows(path: str) -> list[dict]:
    return [json.loads(line) for line in (am.ROOT / path).read_text(encoding="utf-8").splitlines() if line.strip()]


def _available(protocol: dict, names: list[str]) -> bool:
    return all((am.ROOT / protocol["reference"][name]["path"]).is_file() for name in names)


class TestDryRun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = am.load_protocol()
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def report(self, part: str, names: list[str], registration: dict | None = None) -> dict:
        if not _available(self.protocol, names):
            self.skipTest("registered score files are not on this machine")
        run_dir = Path(tempfile.mkdtemp(prefix=f"{part}-", dir=self.tmp.name))
        rows = [row for name in names for row in _rows(self.protocol["reference"][name]["path"])]
        (run_dir / "scores.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                                              encoding="utf-8")
        manifest, _ = am.build_manifest(part, self.protocol)
        return aam.build_report(part, run_dir, protocol=self.protocol, manifest=manifest,
                                registration=registration or {})

    def test_legal_reproduces_mimo(self):
        report = self.report("legal", ["mc116_scores", "mc117_scores_mimo"])
        rules = {name: rule for block in report["families"].values() for name, rule in block["rules"].items()
                 if isinstance(rule, dict)}
        self.assertEqual((rules["M1"]["mean_points"], rules["S1"]["mean_points"]), (5.69, 7.36))
        self.assertEqual((rules["M2"]["mean_points"], rules["S2"]["mean_points"]), (4.07, 26.47))
        self.assertEqual(rules["M1"]["reading"], "OMPF is better than DSHF")
        beside = report["beside_not_tested"]
        self.assertEqual(beside["legal_M"]["gap_muse_minus_mimo"]["OMPF-DSHF"]["muse_minus_other"]["mean_points"], 0.0)
        self.assertEqual(beside["legal_M"]["gap_muse_minus_qwen"]["OMPF-DSHF"]["muse_minus_other"]["mean_points"],
                         14.63)
        self.assertEqual(report["families"]["legal_M"]["rules"]["margin_points"], 2.24)

    def test_reading_reproduces_mimo(self):
        report = self.report("reading", ["mc118_scores_mimo"])
        rules = {name: rule for block in report["families"].values() for name, rule in block["rules"].items()
                 if isinstance(rule, dict)}
        self.assertEqual((rules["R1"]["mean_points"], rules["F1"]["mean_points"]), (-0.47, 5.07))
        beside = report["beside_not_tested"]["reading_R"]
        self.assertEqual(beside["gap_muse_minus_qwen"]["OMPF-DSHF"]["muse_minus_other"]["mean_points"], -2.89)
        self.assertEqual(report["families"]["reading_R"]["n_items"], 400)

    def test_held_out_items_leave_every_family(self):
        manifest, _ = am.build_manifest("reading", self.protocol)
        first = f"{manifest['items'][0]['dataset_id']}:{manifest['items'][0]['item_id']}"
        registration = {"amendments": [{"id": "x", "rule": "hold_out", "part": "reading", "item_keys": [first]}]}
        report = self.report("reading", ["mc118_scores_mimo"], registration)
        self.assertEqual(report["held_out_items"], [first])
        self.assertEqual(report["families"]["reading_R"]["n_items"], 399)

    def test_held_out_attempts_leave_only_their_arm(self):
        keys = ["vi-multimodel-v1-vi-drop-200:1467:O-r1", "vi-multimodel-v1-vi-drop-200:1467:O-r2"]
        registration = {"amendments": [{"id": "A2", "rule": "hold_out_attempts", "part": "reading", "run_keys": keys}]}
        report = self.report("reading", ["mc118_scores_mimo"], registration)
        self.assertEqual(report["held_out_items"], keys)
        self.assertEqual(report["families"]["reading_R"]["n_items"], 400)

    def test_incomplete_cells_fail(self):
        cells = {"a:1": {"DSHF1": {}, "DSHF2": {}, "OMPF1": {}}}
        with self.assertRaises(SystemExit):
            aam.check_complete(cells, ["a:1"], ("DSHF", "OMPF"), "Muse")


if __name__ == "__main__":
    unittest.main()
