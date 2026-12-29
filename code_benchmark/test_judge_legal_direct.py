"""Offline tests for judge_legal_direct: blind packets, label joining and the one-chart rule."""
from __future__ import annotations

import unittest

from code_benchmark import judge_legal_direct as jd


class TestJudgeLegalDirect(unittest.TestCase):
    def setUp(self) -> None:
        self.items = [f"BIDLQA-TR-{i:04d}" for i in range(400)]

    def test_assignment_covers_every_direct_answer_once(self) -> None:
        units = jd.assign(self.items)
        self.assertEqual(units, jd.assign(list(reversed(self.items))))  # seeded, independent of input order
        self.assertEqual(sorted(u["item_id"] for u in units), self.items)
        self.assertEqual(sum(len(u["slots"]) for u in units), 2400 + 8 * 6 * 18)
        for unit in units:
            slots = [tuple(s) for s in unit["slots"]]
            self.assertEqual(len(slots), len(set(slots)))
            self.assertTrue(set(jd.DIRECT) <= set(slots))
            self.assertIn(len(slots), (6, 24))
        for k in range(jd.SHARDS):
            self.assertEqual(sum(len(u["slots"]) == 24 for u in units if u["shard"] == k), jd.ANCHORS_PER_SHARD)

    def test_unit_text_holds_only_the_given_texts(self) -> None:
        text = jd.unit_text("abcd1234", (" Điều 36. ", "Điều nào?", "Điều 36"), ["Điều 36", "  "])
        self.assertEqual(text.splitlines(), ["=== ITEM abcd1234 (2 answers) ===",
                                             "PASSAGE (the law text that holds the gold):", "Điều 36.", "",
                                             "QUESTION: Điều nào?", "GOLD: Điều 36", "--- ANSWER 1 ---", "Điều 36",
                                             "--- ANSWER 2 ---", "(empty)"])

    def test_collect_rejects_missing_and_surplus_labels(self) -> None:
        units = [{"item_id": "x", "jid": "j", "shard": 0, "slots": [["qwen", "C", "1"], ["muse", "C", "2"]]}]
        row = {"label": True, "hedge": False, "gold_suspect": False}
        good = {0: {("j", 1): row, ("j", 2): {**row, "label": False}}}
        out = jd.collect(units, good)
        self.assertTrue(out[("qwen", "C", "1", "x")]["label"])
        self.assertFalse(out[("muse", "C", "2", "x")]["label"])
        with self.assertRaises(SystemExit):
            jd.collect(units, {0: {("j", 1): row}})
        with self.assertRaises(SystemExit):
            jd.collect(units, {0: {**good[0], ("j", 3): row}})

    def test_one_chart_rule_needs_agreement_and_equal_rates(self) -> None:
        same = [(m, i % 2 == 0, i % 2 == 0) for m in jd.MODELS for i in range(100)]
        self.assertTrue(jd.anchor_check(same)["one_chart_allowed"])
        # 4 of 300 labels change, all from wrong to correct in one model: 98.7% agreement but a 4-point shift
        shifted = [("qwen", old, new or i in (1, 3, 5, 7)) if m == "qwen" else (m, old, new)
                   for i, (m, old, new) in enumerate(same)]
        check = jd.anchor_check(shifted)
        self.assertEqual((check["now_only_correct"], check["earlier_only_correct"]), (4, 0))
        self.assertFalse(check["one_chart_allowed"])
        noisy = [(m, old, not new if i % 10 in (0, 1) else new) for i, (m, old, new) in enumerate(same)]
        self.assertFalse(jd.anchor_check(noisy)["one_chart_allowed"])  # equal rates but 80% agreement


if __name__ == "__main__":
    unittest.main()
