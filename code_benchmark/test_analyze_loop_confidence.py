"""Offline tests of the sure/unsure split (no endpoint, no archived answers needed)."""

import json
import unittest

try:
    from code_benchmark import analyze_loop_confidence as lc
except ImportError:
    import analyze_loop_confidence as lc  # type: ignore[no-redef]


def item(b: int, s: int, confidence=None, first="A", second="A"):
    return {"B-r1": {"correct": b, "confidence": confidence, "prediction": first},
            "B-r2": {"correct": b, "prediction": second}, "S-r1": {"correct": s}}


class TestSplit(unittest.TestCase):
    def test_qwen_is_sure_from_the_threshold_on_and_unsure_without_a_probability(self) -> None:
        items = {1: item(1, 0, 0.80), 2: item(0, 1, 0.79), 3: item(0, 1, None)}
        got = lc.split("qwen", items, 0.80)
        self.assertEqual((got["sure"]["n"], got["unsure"]["n"]), (1, 2))
        self.assertEqual((got["unsure"]["direct"], got["unsure"]["cot"]), (0.0, 100.0))

    def test_mimo_is_sure_only_when_two_non_empty_answers_agree(self) -> None:
        items = {1: item(1, 1), 2: item(0, 1, first="A", second="B"), 3: item(0, 0, first="", second="")}
        got = lc.split("mimo", items, 0.80)
        self.assertEqual((got["sure"]["n"], got["unsure"]["n"]), (1, 2))

    def test_a_draw_without_an_answer_is_unsure_and_wrong(self) -> None:
        got = lc.split("mimo", {1: {"S-r1": {"correct": 1}}}, 0.80)
        self.assertEqual(got, {"unsure": {"n": 1, "direct_right": 0, "cot_right": 1, "direct": 0.0, "cot": 100.0}})


class TestReport(unittest.TestCase):
    def test_the_split_adds_up_to_the_registered_scores(self) -> None:
        report = json.loads(lc.OUT.read_text(encoding="utf-8"))
        self.assertEqual(report["threshold"], report["threshold_rule"]["threshold"])
        for student, direct, cot in (("qwen", 69.0, 74.0), ("mimo", 76.3, 78.8)):  # MC-104, thesis figure 4.4
            both = report["new_603"][student]["all"].values()
            n = sum(g["n"] for g in both)
            self.assertEqual(n, 603)
            self.assertEqual(round(100 * sum(g["direct_right"] for g in both) / n, 1), direct)
            self.assertEqual(round(100 * sum(g["cot_right"] for g in both) / n, 1), cot)


if __name__ == "__main__":
    unittest.main()
