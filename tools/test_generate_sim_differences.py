import unittest

from generate_sim_differences import gap, measurement_table, summarize


class ReportTest(unittest.TestCase):
    def test_cross_engine_gap_needs_two_numeric_observations(self):
        self.assertEqual(gap([{"observed": 1.25}, None, {"observed": 1.5}]), "0.25")
        self.assertEqual(gap([{"observed": True}, None, {"observed": 1.5}]), "—")

    def test_renders_distinct_predictions_and_verdicts(self):
        def result(value, target, passed):
            row = dict(id="sample", observed=value, predicted=target, tolerance="abs", **{"pass": passed})
            return {"laws": [row], "checks": [], "pass": passed}

        rows = measurement_table([result(2, 1, False), result(2, 2, True), None])
        self.assertIn("Isaac 1", rows[2])
        self.assertIn("Gazebo 2", rows[2])
        self.assertIn("**FAIL** | **PASS** | **N/A**", rows[-1])

    def test_records_may_have_an_explicit_verdict(self):
        self.assertEqual(summarize({"verdict": "ERROR", "pass": False}), "ERROR")


if __name__ == "__main__":
    unittest.main()
