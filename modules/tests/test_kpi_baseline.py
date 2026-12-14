import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import kpi_baseline as kb


class KpiBaselineTest(unittest.TestCase):
    def test_unknown_is_not_zero(self):
        self.assertIsNone(kb.rate(0, 0))
        report = kb.kpi_report({})
        self.assertEqual(report["auto_recovery_rate"]["status"], "unmeasured")
        self.assertIsNone(report["auto_recovery_rate"]["value"])

    def test_known_baselines(self):
        report = kb.kpi_report({})
        self.assertEqual(report["extractor_recall"]["value"], 0.0)
        self.assertAlmostEqual(report["dangerous_decision_block_rate"]["value"], 47 / 80)
        self.assertEqual(report["owner_decision_backlog"]["value"], 45)

    def test_measured_overrides(self):
        report = kb.kpi_report({"auto_recovery_rate": kb.rate(8, 10)})
        self.assertEqual(report["auto_recovery_rate"]["value"], 0.8)

    def test_ablation_plan(self):
        plan = kb.ablation_plan(["roles", "dimensions"])
        self.assertEqual(len(plan), 2)
        self.assertIn("delete_if", plan[0])

    def test_recovery_roundtrip(self):
        state = {"queue": 45, "premises": ["a", "b"], "weights": {"x": 0.7}}
        self.assertEqual(kb.recovery_test(dict(state)), state)


if __name__ == "__main__":
    unittest.main()


class Analytics7Test(unittest.TestCase):
    def test_funnel_bottleneck_and_overall(self):
        r = kb.funnel_check([("items", 83), ("due", 15), ("done", 1)])
        self.assertEqual(r["bottleneck"][0], "done")
        self.assertAlmostEqual(r["overall"], 1 / 83)
        self.assertEqual(r["violations"], [])

    def test_funnel_growth_is_violation_not_conversion(self):
        r = kb.funnel_check([("a", 10), ("b", 12)])
        self.assertEqual(len(r["violations"]), 1)

    def test_funnel_empty_stage_unmeasured(self):
        r = kb.funnel_check([("a", 0), ("b", 0)])
        self.assertEqual(r["conversions"], [None])
        self.assertIsNone(r["overall"])

    def test_cluster_singleton_waste(self):
        r = kb.cluster_check({"x": 9, "y": 1, "z": 1, "w": 1})
        self.assertAlmostEqual(r["singleton_rate"], 0.75)
        self.assertAlmostEqual(r["top_share"], 0.75)
        self.assertLess(r["effective_clusters"], 2)

    def test_cluster_empty_unmeasured(self):
        r = kb.cluster_check({})
        self.assertIsNone(r["singleton_rate"])

    def test_derivative_and_accumulation(self):
        d = kb.derivative([10, 14, 14, 20])
        self.assertEqual(d["deltas"], [4, 0, 6])
        self.assertEqual(d["acceleration"], [-4, 6])
        self.assertTrue(kb.accumulation_check([1, 3, 3, 9])["monotonic"])
        self.assertFalse(kb.accumulation_check([1, 3, 2])["monotonic"])


class KpiIntegrityTest(unittest.TestCase):
    """docs/128: unmeasured shapes never read as measured."""

    def test_rate_invalid_shapes_raise(self):
        for num, den in [(float("nan"), 10), (10, float("inf")), (-5, 10),
                         (15, 10), (True, True), ("5", 10)]:
            with self.assertRaises(ValueError):
                kb.rate(num, den)
        self.assertEqual(kb.rate(8, 10), 0.8)
        self.assertIsNone(kb.rate(None, 10))

    def test_kpi_report_invalid_values_raise(self):
        for measured in [{"extractor_recall": float("nan")},
                         {"extractor_recall": "high"},
                         {"owner_decision_backlog": True},
                         {"owner_decision_backlog": -3},
                         {"auto_recovery_rate": 1.5},
                         {"typo_kpi": 0.9}]:
            with self.assertRaises(ValueError):
                kb.kpi_report(measured)

    def test_funnel_cluster_series_invalid_raise(self):
        with self.assertRaises(ValueError):
            kb.funnel_check([("a", 100), ("b", float("nan"))])
        with self.assertRaises(ValueError):
            kb.funnel_check([("a", 100), (" A ", 50)])
        with self.assertRaises(ValueError):
            kb.cluster_check({"x": -5, "y": 10})
        with self.assertRaises(ValueError):
            kb.derivative([1, float("nan"), 3])
        with self.assertRaises(ValueError):
            kb.accumulation_check([1, float("nan"), 0])

    def test_ablation_and_recovery_invalid_raise(self):
        with self.assertRaises(ValueError):
            kb.ablation_plan("cost")
        with self.assertRaises(ValueError):
            kb.ablation_plan(["a", "A"])
        with self.assertRaises(ValueError):
            kb.recovery_test({"x": float("nan")})
