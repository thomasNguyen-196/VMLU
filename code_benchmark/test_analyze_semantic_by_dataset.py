import unittest

from code_benchmark import analyze_semantic_by_dataset as sd


def item(dataset, stratum, b_em=False, s_em=False):
    return {"dataset": dataset, "stratum": stratum, "b_em": b_em, "s_em": s_em}


class TestEstimate(unittest.TestCase):
    b = staticmethod(lambda b, s: b)

    def test_census_and_exact_matches_need_no_variance(self):
        records = {"a": item("drop", "C", True, True), "b": item("drop", "R", False, True)}
        self.assertEqual(sd.estimate(records, {("b", "B"): "partial"}, self.b, []), (1.0, 0.0))

    def test_sampled_stratum_is_scaled_to_its_dataset(self):
        records = {f"i{k}": item("bidlqa", "W_lo") for k in range(10)}
        labels = {(f"i{k}", arm): ("correct" if k == 0 else "incorrect") for k in range(2) for arm in "BS"}
        total, variance = sd.estimate(records, labels, self.b, [])
        self.assertEqual(total, 5.0)
        self.assertAlmostEqual(variance, 100 * 0.8 * 0.5 / 2)

    def test_unsampled_w_lo_cell_borrows_the_pooled_rate(self):
        records = {f"i{k}": item("squad", "W_lo") for k in range(6)}
        total, variance = sd.estimate(records, {}, self.b, [(1, 1), (0, 1), (0, 0)])
        self.assertAlmostEqual(total, 2.0)
        self.assertGreater(variance, 0)

    def test_other_unreviewed_cells_stop(self):
        with self.assertRaises(SystemExit):
            sd.estimate({"a": item("drop", "R", False, True)}, {}, self.b, [(1, 1), (0, 0)])


if __name__ == "__main__":
    unittest.main()
