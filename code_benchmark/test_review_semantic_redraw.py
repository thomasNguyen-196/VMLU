"""Offline tests of review_semantic_redraw: .venv/bin/python -m unittest code_benchmark.test_review_semantic_redraw"""
from __future__ import annotations

import unittest

from code_benchmark import review_semantic_redraw as rr


def item(stratum: str, em: tuple[bool, ...], text: tuple[str, ...], passage: str = "p") -> dict:
    return {"stratum": stratum, "passage": passage, "gold": "Điều 80", "em": dict(zip(rr.DRAWS, em, strict=True)),
            "text": dict(zip(rr.DRAWS, text, strict=True))}


class RedrawTest(unittest.TestCase):
    def test_exact_answers_get_no_unit_and_equal_texts_share_one(self):
        units = rr.units_of({"a": item("G", (True, False, False), ("Điều 80", "Bảo mật", "bảo mật")),
                             "b": item("C", (True, True, True), ("Điều 80",) * 3)})
        self.assertEqual(units, [{"item_key": "a", "draws": ["S1", "B2"]}])

    def test_review_keeps_first_review_items_and_all_of_c(self):
        items = {"a": item("G", (True, False, True), ("",) * 3), "b": item("C", (True, True, False), ("",) * 3),
                 "c": item("W_lo", (False,) * 3, ("",) * 3)}
        self.assertEqual(list(rr.in_review(items, [{"item_key": "a"}])), ["a", "b"])

    def test_totals_use_stratum_weights_and_difference_adds_up(self):
        items = {f"w{i}": item("W_hi:bidlqa", (False,) * 3, ("x", "y", "z"), f"p{i}") for i in range(8)}
        items |= {f"g{i}": item("G", (True, False, True), ("x", "y", "z"), f"q{i}") for i in range(2)}
        chosen = {k: v for k, v in items.items() if k in {"w0", "w1", "g0", "g1"}}
        right = {("w0", "B1"), ("w0", "B2"), ("w1", "S1")}
        rows = rr.to_rows(items, chosen, lambda k, d: "correct" if (k, d) in right else "partial")
        got = rr.summarise(rows)
        self.assertEqual(got["population"], 10)
        self.assertEqual(got["broken_cot"]["items"], 6.0)  # g0, g1 count once, w0 stands for four items
        self.assertEqual(got["broken_reask"]["items"], 0.0)
        self.assertEqual(got["broken_cot_minus_reask"]["items"], 6.0)
        self.assertEqual(got["fixed_cot"]["items"], 4.0)
        self.assertEqual(got["fixed_reask"]["items"], 0.0)

    def test_question_wording_rule(self):
        self.assertTrue(rr.ASKS_NUMBER.search("Điều nào trong Luật Đấu thầu quy định về bảo mật?"))
        self.assertFalse(rr.ASKS_NUMBER.search("Điều 67 quy định nội dung gì?"))


if __name__ == "__main__":
    unittest.main()
