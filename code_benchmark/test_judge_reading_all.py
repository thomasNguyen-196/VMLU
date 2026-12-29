"""Offline tests of the by-meaning pass over every reading answer; run from the repo root."""
from __future__ import annotations

import json
import unittest

from code_benchmark import judge_reading_all as ja
from code_benchmark import plot_ch4_baseline as plot4
from code_benchmark import plot_ch5_charts as plot5


def row(prediction: str, gold: str = "5 ngày") -> dict:
    return {"prediction": prediction, "gold_answer": gold, "raw_response": prediction}


class Grouping(unittest.TestCase):
    def test_exact_and_empty_answers_are_not_read(self) -> None:
        rows = {("r", "qwen", "B-r1", "d:1"): row("**5 ngày**."), ("r", "qwen", "B-r2", "d:1"): row(""),
                ("r", "qwen", "S-r1", "d:1"): row("05 ngày")}
        self.assertEqual(ja.group(rows), {("d:1", "05 ngày"): [("r", "qwen", "S-r1", "d:1")]})

    def test_equal_answers_of_one_item_share_a_unit_across_models(self) -> None:
        rows = {("a", "qwen", "B-r1", "d:1"): row("6 ngày"), ("b", "mimo", "S-r3", "d:1"): row("6 Ngày."),
                ("a", "qwen", "B-r1", "d:2"): row("6 ngày")}
        self.assertEqual({k: len(v) for k, v in ja.group(rows).items()}, {("d:1", "6 ngày"): 2, ("d:2", "6 ngày"): 1})


class Arms(unittest.TestCase):
    def test_the_direct_arms_do_not_take_in_the_omp_arms(self) -> None:
        rows = {("reading400", "qwen", f"{arm}-r1", "d:1"): row(arm) for arm in ("C", "O", "DSHF", "OMPF", "OMPS")}
        self.assertEqual({s[2] for s in ja.of_arms(rows, ja.DIRECT_ARMS)}, {"C-r1", "O-r1"})
        self.assertEqual({s[2] for s in ja.of_arms(rows, ja.AGENT_ARMS)}, {"DSHF-r1", "OMPF-r1", "OMPS-r1"})


class Grades(unittest.TestCase):
    def test_exact_is_right_empty_is_wrong_and_the_rest_needs_a_label(self) -> None:
        labels = {("d:1", "05 ngày"): "partial"}
        self.assertEqual([ja.grade(row(t), "d:1", labels) for t in ("5 ngày.", "", "05 ngày")], ["correct", "incorrect", "partial"])
        with self.assertRaises(SystemExit):
            ja.grade(row("6 ngày"), "d:1", labels)

    def test_the_rule_for_mixing_old_and_new_labels(self) -> None:
        self.assertTrue(ja.reliability([(True, True)] * 98 + [(True, False), (False, True)])["together_allowed"])
        self.assertFalse(ja.reliability([(True, True)] * 94 + [(True, False)] * 6)["together_allowed"])
        self.assertFalse(ja.reliability([(True, True)] * 96 + [(True, False)] * 4)["together_allowed"])

    def test_fixed_and_broken(self) -> None:
        self.assertEqual({k: v for k, v in ja.changes({"a": 0.0, "b": 1.0, "c": 1.0}, {"a": 1.0, "b": 0.0, "c": 1.0}).items()
                          if k != "mcnemar_p"}, {"fixed": 1, "broken": 1})


class ThesisFigures(unittest.TestCase):
    """The figures of the thesis draw reading by meaning, from the published result files."""

    def test_no_thesis_figure_draws_a_token_score(self) -> None:
        for fn in (plot4.fig_four_models, plot4.fig_wide, plot4.fig_loop, plot5.fig_scores, plot5.fig_scores_reading, plot5.fig_mc119):
            text = "\n".join(fn()[2])
            self.assertIn("theo nghĩa", text, fn.__name__)
            for word in ("token-F1", "recall", "≈"):
                self.assertNotIn(word, text, fn.__name__)

    def test_figure_4_3_has_the_same_items_for_both_models(self) -> None:
        qwen, mimo = plot4.wide_columns()
        self.assertEqual((qwen[0], mimo[0]), ("Qwen3.5-9B", "MiMo V2.6 Flash"))
        self.assertEqual([row[0] for row in qwen[3]], [row[0] for row in mimo[3]])
        design = json.loads((ja.DOCS / "results.json").read_text(encoding="utf-8"))["chapter4_strict"]["4.3"]
        for (_, (before, after)), key in zip(qwen[2], ("squad", "drop", "bidlqa"), strict=True):
            self.assertAlmostEqual(before, design[key]["B"], delta=0.006)
            self.assertAlmostEqual(after, design[key]["S"], delta=0.006)

    def test_figure_4_5_marks_the_cells_that_pass_holm(self) -> None:
        met = {(model, row[0]) for model in ("qwen", "mimo") for row in plot4.loop_rows(model) if row[1][3]}
        self.assertEqual(met, {("qwen", "VMLU valid"), ("mimo", "VMLU valid"), ("qwen", "Vi-DROP"), ("qwen", "ViBidLQA")})


if __name__ == "__main__":
    unittest.main()
