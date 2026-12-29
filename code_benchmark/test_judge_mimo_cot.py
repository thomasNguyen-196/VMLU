"""Offline tests of the MiMo by-meaning pass. .venv/bin/python -m unittest code_benchmark.test_judge_mimo_cot"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from code_benchmark import judge_mimo_cot as jm
from code_benchmark import plot_ch4_baseline as plot

SQUAD, LAW = "vi-multimodel-v1-vi-squad-200:1", "vi-multimodel-v1-bidlqa-test:9"


class TestUnits(unittest.TestCase):
    def rows(self):
        texts = {("mimo", "B", SQUAD): "**Hà Nội**", ("mimo", "S", SQUAD): "hà nội.", ("qwen", "B", SQUAD): "Hà Nội",
                 ("qwen", "S", SQUAD): "Huế", ("mimo", "B", LAW): "Điều 5", ("mimo", "S", LAW): "Điều 6"}
        return {slot: {"prediction": text} for slot, text in texts.items()}

    def test_equal_answers_of_an_item_share_a_unit_and_only_anchors_of_qwen_enter(self):
        units = jm.units_of(self.rows(), {("qwen", "B", SQUAD)})
        self.assertEqual(sorted(len(u["slots"]) for u in units), [1, 1, 3])
        self.assertNotIn(["qwen", "S"], [s for u in units for s in u["slots"]])
        self.assertEqual(units, jm.units_of(self.rows(), {("qwen", "B", SQUAD)}))

    def test_a_block_names_no_model_arm_or_score(self):
        text = jm.block("U0001", "task", "Ở đâu?", "Hà  Nội", jm.plain("**Hà Nội**\n`x`"))
        self.assertEqual(text.splitlines()[-1], "candidate_answer: Hà Nội x")
        for word in ("mimo", "qwen", "arm", "CoT", "f1"):
            self.assertNotIn(word, text)

    def test_a_long_answer_is_wrapped_and_never_cut(self):
        answer = " ".join(f"từ{i}" for i in range(900))
        lines = jm.block("U0001", "task", "q", "g", answer).splitlines()
        self.assertLessEqual(max(map(len, lines)), 1100)
        self.assertEqual(" ".join(" ".join(lines[4:]).split()), f"candidate_answer: {answer}")

    def test_missing_labels_are_an_error(self):
        units = [{"unit_id": "U0001", "shard": 0, "item_key": SQUAD, "slots": [["mimo", "B"], ["qwen", "B"]]}]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "labels"
            folder.mkdir()
            for k in range(jm.SHARDS):
                (folder / f"shard_{k:02d}.jsonl").write_text("", encoding="utf-8")
            with self.assertRaises(SystemExit):
                jm.label_slots(units, Path(tmp))
            (folder / "shard_00.jsonl").write_text(json.dumps({"unit_id": "U0001", "label": "partial"}), encoding="utf-8")
            self.assertEqual(set(jm.label_slots(units, Path(tmp)).values()), {"partial"})


class TestPublishedResults(unittest.TestCase):
    """The numbers the thesis carries, read from the tracked results."""

    def test_the_figure_covers_both_models_and_names_estimates(self):
        columns = plot.wide_columns()
        self.assertEqual([c[0] for c in columns], ["Qwen3.5-9B", "MiMo V2.6 Flash"])
        self.assertEqual([row[0] for row in columns[0][4]], [row[0] for row in columns[1][4]])
        self.assertEqual([row[3] for row in columns[0][4]], [True, True, False, False, False])
        self.assertTrue(all(row[3] for row in columns[1][4]))

    def test_the_redraw_table_and_the_figure_agree_on_vibidlqa(self):
        main = json.loads((jm.DOCS / "results.json").read_text(encoding="utf-8"))["qwen_by_this_judge"]["bidlqa"]
        table = json.loads((jm.DOCS / "results_redraw.json").read_text(encoding="utf-8"))["strict"]
        for name, key in (("fixed", "fixed_cot"), ("broken", "broken_cot")):
            self.assertAlmostEqual(main[name], table[key]["items"], delta=0.05)
        for arm in "BS":
            self.assertAlmostEqual(main[arm], 100 * table[f"right_{arm}1"]["items"] / 591, delta=0.05)


class TestAnalysis(unittest.TestCase):
    def test_the_rule_for_qwens_bars(self):
        old = {("qwen", arm, f"{SQUAD}{i}"): "correct" if i % 2 else "partial" for arm in "BS" for i in range(50)}
        old.update({("qwen", arm, f"{key}{i}"): "correct" for arm in "BS" for i in range(2)
                    for key in (LAW, "vi-multimodel-v1-vi-drop-200:")})
        self.assertTrue(jm.anchor_check(old, dict(old))["qwen_bars_stay"])
        milder = {s: "correct" if v == "partial" and s[1] == "S" and s[2][-1] in "02" else v for s, v in old.items()}
        check = jm.anchor_check(old, milder)
        self.assertGreater(check["largest_arm_gap_points"], 3)
        self.assertFalse(check["qwen_bars_stay"])

    def test_fixed_broken_and_difference(self):
        keys = [f"{SQUAD}{i}" for i in range(4)]
        score = {(k, "B"): float(i == 0) for i, k in enumerate(keys)} | {(k, "S"): float(i in (1, 2)) for i, k in enumerate(keys)}
        got = jm.compare(keys, {k: k for k in keys}, score)
        self.assertEqual((got["B"], got["S"], got["fixed"], got["broken"]), (25.0, 50.0, 2, 1))
        self.assertEqual(got["S_minus_B"]["mean_points"], 25.0)

    def test_the_sign_flip_moves_whole_passages(self):
        self.assertAlmostEqual(jm.clustered({"p": [1.0] * 8, "q": [0.0]})["p"], 1.0)
        self.assertLess(jm.clustered({str(i): [1.0] for i in range(12)})["p"], 0.01)


if __name__ == "__main__":
    unittest.main()
