"""Offline tests of the second reading of every Opus 5.5 label by Opus 5.6; run from the repo root."""
from __future__ import annotations

import unittest

from code_benchmark import regrade_agents as rg


def row(raw: str, prediction: str | None = None, gold: str = "5 ngày") -> dict:
    return {"raw_response": raw, "prediction": raw if prediction is None else prediction, "gold_answer": gold}


class Rules(unittest.TestCase):
    def test_exact_in_raw_or_prediction_is_right_and_empty_is_wrong(self) -> None:
        cases = [row("**5 ngày**."), row("Theo khoản 1, đáp án là: 5 ngày", "5 ngày"), row(""), row("05 ngày"), row("abc", "")]
        self.assertEqual([rg.verdict(r) for r in cases], [True, True, False, None, None])

    def test_equal_raw_answers_of_one_item_share_a_unit(self) -> None:
        rows = {("qwen", "DSHF", "1", "a"): row("6 ngày"), ("muse", "OMPS", "2", "a"): row("6 Ngày."),
                ("mimo", "OMPF", "1", "a"): row("6 ngày, theo khoản 2"), ("qwen", "DSHF", "1", "b"): row("6 ngày")}
        self.assertEqual({k: len(v) for k, v in rg.to_read(rows).items()},
                         {("a", "6 ngày"): 2, ("a", "6 ngày, theo khoản 2"): 1, ("b", "6 ngày"): 1})

    def test_every_cell_gets_the_grade_of_its_unit(self) -> None:
        rows = {("qwen", "DSHF", "1", "a"): row("6 ngày"), ("muse", "OMPS", "2", "a"): row("6 Ngày."), ("mimo", "OMPF", "1", "a"): row("5 ngày")}
        self.assertEqual(rg.grades(rows, {("a", "6 ngày"): {"label": False}}),
                         {("qwen", "DSHF", "1", "a"): False, ("muse", "OMPS", "2", "a"): False, ("mimo", "OMPF", "1", "a"): True})


class Labels(unittest.TestCase):
    units = [{"item": "a", "jid": "x1", "shard": 0, "answers": ["6 ngày", "7 ngày"]}]

    def test_a_missing_or_surplus_label_stops_the_join(self) -> None:
        full = {0: {("x1", 1): {"label": True}, ("x1", 2): {"label": False}}}
        self.assertEqual(rg.collect(self.units, full), {("a", "6 ngày"): {"label": True}, ("a", "7 ngày"): {"label": False}})
        with self.assertRaises(SystemExit):
            rg.collect(self.units, {0: {("x1", 1): {"label": True}}})
        with self.assertRaises(SystemExit):
            rg.collect(self.units, {0: {**full[0], ("x1", 3): {"label": True}}})

    def test_packets_name_no_model_arm_or_draw(self) -> None:
        text = rg.unit_text("legal", "x1", "Điều 4. " + "a " * 1500, "Hỏi gì?", "5 ngày", ["6 ngày"])
        self.assertLess(max(map(len, text.splitlines())), 1001)
        for word in ("qwen", "mimo", "muse", "DSHF", "OMPF", "OMPS", "-r1"):
            self.assertNotIn(word.lower(), text.lower())


class Numbers(unittest.TestCase):
    def test_an_item_is_suspect_when_half_of_its_read_answers_say_so(self) -> None:
        rows = {("qwen", "DSHF", "1", "a"): row("6 ngày"), ("qwen", "DSHF", "2", "a"): row("7 ngày"), ("qwen", "OMPF", "1", "a"): row("5 ngày"),
                ("qwen", "DSHF", "1", "b"): row("6 ngày"), ("qwen", "DSHF", "2", "b"): row("7 ngày"), ("qwen", "OMPF", "1", "b"): row("8 ngày")}
        flags = {c: c[1:3] == ("DSHF", "1") for c in rows}
        self.assertEqual(rg.suspect_items(rows, flags), {"a"})

    def test_a_changed_conclusion_is_a_change_of_sign_or_of_significance(self) -> None:
        t = lambda mean, p: {"mean_points": mean, "p": p}  # noqa: E731
        block = {"legal": {"opus_5_6": {"arms": {}, "interaction": t(2.0, 0.2), "gap": {"qwen": {**t(-1.0, 0.04), "p_holm": 0.12}, "mimo": t(1.0, 0.5)}},
                           "opus_5_5": {"arms": {}, "interaction": t(3.0, 0.3), "gap": {"qwen": {**t(-1.2, 0.01), "p_holm": 0.03}, "mimo": t(-1.0, 0.5)}}}}
        self.assertEqual([c["test"] for c in rg.changed(block)], ["gap:qwen", "gap:mimo"])


if __name__ == "__main__":
    unittest.main()
