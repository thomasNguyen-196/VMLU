"""Offline tests of the exploratory strict-letter recount of MC-119 (explore_agent_muse_strict)."""
from __future__ import annotations

import unittest

from code_benchmark import explore_agent_muse_strict as ems


class TestReading(unittest.TestCase):
    def test_readings(self):
        lone_right = {"raw_response": "**B**", "gold_answer": "B", "correct": 1}
        long_right = {"raw_response": "Theo Điều 5, đáp án là B.", "gold_answer": "B", "correct": 1}
        lone_wrong = {"raw_response": "C.", "gold_answer": "B", "correct": 0}
        self.assertEqual([ems.reading(lone_right, r) for r in ems.READINGS], [1.0, 1.0, 1.0])
        self.assertEqual([ems.reading(long_right, r) for r in ems.READINGS], [1.0, 0.0, 0.0])
        self.assertEqual([ems.reading(lone_wrong, r) for r in ems.READINGS], [0.0, 0.0, 1.0])

    def test_arm_cell(self):
        cells = {"k": {"B1": {"raw_response": "A", "gold_answer": "A", "correct": 1},
                       "B2": {"raw_response": "Đáp án A vì ...", "gold_answer": "A", "correct": 1}}}
        cell = ems.arm_cell(cells, ["k"], "B")
        self.assertEqual((cell["lone_letter_pct"], cell["registered_pct"], cell["strict_pct"]), (50.0, 100.0, 50.0))


if __name__ == "__main__":
    unittest.main()
