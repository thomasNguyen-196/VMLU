"""Offline tests of the whole-set oracle test (openspec change diagnostic-legal-oracle-full). No endpoint is called.

  .venv/bin/python -m unittest code_benchmark.test_diagnostic_legal_oracle_full
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from code_benchmark import analyze_legal_oracle_full as alof
from code_benchmark import diagnostic_legal_oracle as lo
from code_benchmark import diagnostic_legal_oracle_full as lof
from code_benchmark import diagnostic_prospective as dp
from code_benchmark import run_legal_oracle_full as rlof
from code_benchmark import vi_multimodel as v1

URL = "https://hethongphapluat.com/luat-mau.html"


def record(item_id: str, found: bool = True) -> dict:
    text = "Điều 5. Nghĩa vụ\n1. Khoản một."
    provision = {"doc_id": "38/2019/QH14", "doc_title": "Luật mẫu", "locator": "Điều 5", "text": text,
                 "text_sha256": v1.sha256_bytes(text.encode("utf-8")), "source_ref": URL}
    return {"dataset_id": lof.DATASET, "item_id": item_id, "provisions": [provision] if found else [],
            "support": "supports_gold" if found else "not_found", "label_source": "agent", "located_by": "test"}


class TestPool(unittest.TestCase):
    def setUp(self):
        self.protocol = lof.load_protocol()
        self.pool = lof.load_pool(self.protocol)

    def test_the_pool_is_mc101s_and_the_new_items_are_the_ones_mc100_did_not_run(self):
        old = {item for items in self.pool["strata"].values() for item in items}
        self.assertEqual((len(self.pool["pool"]), len(old), len(self.pool["new"])), (134, 56, 78))
        self.assertEqual(old | set(self.pool["new"]), set(self.pool["pool"]))
        self.assertEqual(set(self.pool["mc100"]), old)

    def test_batches_cover_the_new_items_once_in_order(self):
        cut = lof.batches(self.pool["new"])
        self.assertEqual([len(part) for part in cut], [13] * 6)
        self.assertEqual([item for part in cut for item in part], self.pool["new"])

    def test_a_changed_frozen_manifest_is_refused(self):
        manifest = lo.load_frozen_manifest()
        with self.assertRaises(SystemExit):
            lof._registered({**manifest, "n": 1}, lo.REGISTRATION_PATH, "MC-100")  # noqa: SLF001


class TestLocator(unittest.TestCase):
    def test_a_chapter_of_the_document_is_not_an_attachment(self):
        self.assertEqual(lof.chapter_locator("Chương iii kèm theo, Điều 44"), "Chương III, Điều 44")
        for locator in ("Quy chế kèm theo, Điều 2", "Điều 12, khoản 6"):
            self.assertEqual(lof.chapter_locator(locator), locator)


class TestManifest(unittest.TestCase):
    def test_mc100s_prompts_are_kept_and_the_new_items_get_theirs(self):
        pool = lof.load_pool(lof.load_protocol())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "evidence.jsonl"
            v1.write_jsonl_atomic(path, [record(item, index > 0) for index, item in enumerate(pool["new"])])
            manifest, rebuilt = lof.build_manifest(evidence_path=path)
        # 53 of MC-100's items and 77 new ones have a provision; two draws each.
        self.assertEqual(manifest["arm_counts"], {"B": 268, "O": 260})
        self.assertEqual(manifest["n"], len(rebuilt))
        frozen, templates = lo.legal_items(), dp.load_templates()
        mc100 = {(row["item_id"], row["replicate_id"]): row["prompt_sha256"] for row in lo.load_frozen_manifest()["items"]}
        for item in rebuilt.values():
            base = frozen[item.item_id]
            if dp.arm_of_replicate(item.replicate_id) == "B":
                self.assertEqual(item.prompt, base.prompt)
            elif item.item_id in pool["new"]:
                block = dp.render_evidence_block(record(item.item_id)["provisions"], templates)
                self.assertEqual(item.prompt, block + base.prompt)
            key = (item.item_id, item.replicate_id)
            if key in mc100:  # byte for byte what MC-100 sent
                self.assertEqual(v1.sha256_bytes(item.prompt.encode("utf-8")), mc100[key])
            self.assertNotIn(f"Đáp án: {base.gold_answer}", item.prompt)


class TestAnalysis(unittest.TestCase):
    @staticmethod
    def cell(**arms: tuple[int, int]) -> dict:
        return {f"{arm}{draw + 1}": {"correct": value, "prediction": "A"}
                for arm, values in arms.items() for draw, value in enumerate(values)}

    def test_an_item_without_a_provision_counts_with_no_difference(self):
        cells = {"a": self.cell(B=(0, 0), O=(1, 1)), "b": self.cell(B=(1, 0)), "c": self.cell(B=(1, 1), O=(0, 1))}
        result = alof.block(["a", "b", "c"], cells)
        self.assertEqual((result["n"], result["with_provision"]), (3, 2))
        self.assertEqual((result["B_correct_items"], result["O_correct_items"]), (1.5, 2.0))
        self.assertEqual(result["O_versus_B"]["mean_points"], 16.67)
        self.assertEqual((result["clear_rescues"], result["clear_regressions"]), (1, 0))

    def test_the_reading_rule_needs_a_gain_and_significance(self):
        def primary(points: float, p: float) -> dict:
            return {"O_versus_B": {"mean_points": points, "sign_flip_p": p}}
        self.assertTrue(alof.reading_rule(primary(5.0, 0.01), 0.05)["raises_the_whole_set"])
        self.assertFalse(alof.reading_rule(primary(5.0, 0.05), 0.05)["raises_the_whole_set"])
        self.assertFalse(alof.reading_rule(primary(-5.0, 0.01), 0.05)["raises_the_whole_set"])

    def test_gains_are_taken_over_the_b_of_their_own_run(self):
        here = {"a": self.cell(B=(0, 0), O=(1, 1)), "b": self.cell(B=(1, 1), O=(1, 1))}
        mc101 = {"a": self.cell(B=(1, 0), K=(1, 1)), "b": self.cell(B=(1, 1), K=(1, 1))}
        result = alof.against_bm25(["a", "b"], here, mc101)
        self.assertEqual((result["O_gain_points"], result["K_gain_points"]), (50.0, 25.0))
        self.assertEqual(result["share_of_O_gain_kept_by_K"], 0.5)
        self.assertEqual((result["B_here"], result["B_in_mc101"]), (50.0, 75.0))


class TestRunnerGates(unittest.TestCase):
    def test_gates(self):
        campaign = {"model": {"endpoint_host": "gateway.example", "endpoint_path": "/v1", "requested_id": "qwen"}}
        manifest = {name: "x" for name in rlof.FROZEN_KEYS}
        registration = {"card_ids": {lof.PHASE: "MC-120"}, "card_files": {lof.PHASE: "missing.md"},
                        "frozen": {**manifest, "mc100_evidence_sha256": "y"}}
        env = {"OPENAI_BASE_URL": "https://gateway.example/v1", "OPENAI_MODEL": "qwen", "OPENAI_API_KEY": "k"}
        gates = {gate.name: gate.ok for gate in rlof.evaluate_gates(campaign, manifest, registration, env,
                                                                     card_text="## MC-120 — test\n")}
        self.assertEqual(gates, {"card_registered": True, "detail_card": False, "frozen_hashes": False,
                                 "endpoint_identity": True})


if __name__ == "__main__":
    unittest.main()
