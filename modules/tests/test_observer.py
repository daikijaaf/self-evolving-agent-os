import unittest
from modules.observer import (OBSERVERS, observe, unobserved,
    dialogue_gate, coverage, classify_layer, layer_map,
    vocabulary_gaps, governor, degrees, PREMISE_FATES)

class TestObserver(unittest.TestCase):
    def test_registry(self):
        for name in ("metacognition", "supervisor", "owner",
                     "external_ai", "future_self", "premise_gate"):
            self.assertIn(name, OBSERVERS)
            self.assertTrue(OBSERVERS[name]["blind_spots"])
    def test_unobserved_not_zero(self):
        u = unobserved("state")
        self.assertIsNone(u["value"])
        self.assertEqual(u["status"], "unmeasured")
        self.assertFalse(u["claim_allowed"])
        r = observe("t", "owner", observed_at=100)
        self.assertIsNone(r["value"])
        self.assertFalse(r["claim_allowed"])
    def test_lag(self):
        r = observe("t", "supervisor", observed_at=4600,
                    state_at=1000, value=1, evidence="log")
        self.assertEqual(r["lag_seconds"], 3600)
        with self.assertRaises(ValueError):
            observe("t", "owner", observed_at=1, state_at=2,
                    value=1, evidence="x")
    def test_observation_effect_flagged(self):
        r = observe("t", "owner", observed_at=10, state_at=9,
                    value=1, evidence="x")
        self.assertTrue(r["observation_effect"]["changes_target"])
        self.assertEqual(r["observation_effect"]["status"],
                         "unmeasured")
        r2 = observe("t", "owner", observed_at=10, state_at=9,
                     value=1, evidence="x", effect_estimate=0.2)
        self.assertEqual(r2["observation_effect"]["status"],
                         "estimated")
    def test_value_requires_evidence(self):
        with self.assertRaises(ValueError):
            observe("t", "owner", observed_at=1, value=5)
    def test_dialogue_gate_needs_independent(self):
        kw = dict(evidence="e", premise_fate="survived",
                  counterargument="c", credibility=0.5,
                  cost_risk_time={"cost": 1, "risk": 0.1,
                                  "time_estimate": 5},
                  owner_value_ref="v")
        self_only = dialogue_gate("claim", **kw)
        self.assertEqual(self_only["status"], "hypothesis")
        self.assertIn("independent_observer",
                      self_only["missing"])
        with_owner = dialogue_gate(
            "claim", observers=("metacognition", "owner"), **kw)
        self.assertEqual(with_owner["status"],
                         "conclusion-eligible")
        missing = dialogue_gate("claim",
                                observers=("owner",))
        self.assertEqual(missing["status"], "hypothesis")
    def test_coverage_correlated_discount(self):
        items = [
            {"observers": ["metacognition", "supervisor",
                           "future_self"]},
            {"observers": ["owner"]},
            {"observers": []},
        ]
        c = coverage(items)
        self.assertEqual(c["independent_covered"], 1)
        self.assertAlmostEqual(c["fraction"], 0.333, places=3)
        self.assertIsNone(coverage([])["fraction"])
    def test_regime_test(self):
        self.assertEqual(
            classify_layer("hunger", 5, 5)["class"],
            "instinct-near")
        self.assertEqual(
            classify_layer("allocation-by-status", 0, 4,
                           disappeared_with_regime=True)["class"],
            "surface")
        self.assertEqual(
            classify_layer("meaning-seeking", 2, 4)["class"],
            "undecided")
        self.assertEqual(classify_layer("x")["class"],
                         "undecided")
    def test_layer_map_resolution(self):
        self.assertLess(len(layer_map("coarse")["cuts"]),
                        len(layer_map("fine")["cuts"]))
        self.assertTrue(layer_map()["map_changes_terrain"])
    def test_vocabulary_gaps(self):
        g = vocabulary_gaps(["a", "b", "c"], ["a"])
        self.assertEqual(g["gaps"], ["b", "c"])
        self.assertEqual(g["invisible_count"], 2)
    def test_governor(self):
        self.assertEqual(governor(10, 5)["action"], "stop")
        self.assertEqual(governor(1, 5)["action"], "continue")
        self.assertEqual(governor(1, None)["action"],
                         "measure_first")
        self.assertEqual(
            governor(0, 100, cycles_without_change=2)["action"],
            "stop")
    def test_degrees_held(self):
        d = degrees()
        self.assertEqual((d["soul"], d["vessel"], d["proof"]),
                         (81, 90, 31))
        self.assertEqual(d["observer_field_effect"],
                         "unmeasured")
        self.assertTrue(PREMISE_FATES)

    def test_invalid_numbers_not_claimed(self):
        # docs/110: NaN/inf/bool/whitespace must not become
        # claim_allowed, governor continue, or instinct-near.
        for kw in (dict(value=1, evidence="   "),
                   dict(value=float("nan"), evidence="e"),
                   dict(value=float("inf"), evidence="e"),
                   dict(value=1, evidence="e",
                        effect_estimate=float("nan"))):
            with self.assertRaises(ValueError):
                observe("t", "owner", observed_at=10,
                        state_at=9, **kw)
        with self.assertRaises(ValueError):
            observe("t", "owner", observed_at=True,
                    state_at=False, value=1, evidence="e")
        # non-numeric observed values stay legitimate
        self.assertTrue(observe(
            "t", "owner", observed_at=10, state_at=9,
            value="high", evidence="log")["claim_allowed"])
        for args, kw in (((float("nan"), 1), {}),
                         ((1, float("nan")), {}),
                         ((-100, 1), {}),
                         ((1, float("inf")), {}),
                         ((0, 1), {"cycles_without_change": "99"})):
            self.assertEqual(governor(*args, **kw)["action"],
                             "measure_first")
        self.assertEqual(classify_layer("x", 5, 3)["class"],
                         "undecided")
        self.assertEqual(classify_layer("x", -1, 3)["class"],
                         "undecided")

    def test_registry_and_shapes_not_claimed(self):
        # docs/135: mutable registry let self-observation flip
        # to independent (coverage 0.0 -> 1.0) or a fake
        # independent observer be added.
        with self.assertRaises(TypeError):
            OBSERVERS["metacognition"]["independent"] = True
        with self.assertRaises(TypeError):
            OBSERVERS["fake"] = {"family": "x",
                                  "independent": True}
        with self.assertRaises(TypeError):
            PREMISE_FATES["x"] = "survived"
        self.assertEqual(coverage(
            [{"observers": ["metacognition"]}])["fraction"], 0.0)
        for fn in (
                lambda: observe("t", "owner", 100, value=True,
                                evidence="e"),
                lambda: observe("", "owner", 100, value=1,
                                evidence="e"),
                lambda: observe("t", "owner", None, value=1,
                                evidence="e"),
                lambda: observe("t", ["owner"], 100),
                lambda: coverage("abc"),
                lambda: coverage([42]),
                lambda: coverage([{"observers": "owner"}]),
                lambda: coverage([{"observers": ["ownerr"]}]),
                lambda: vocabulary_gaps("abc", ["a"]),
                lambda: layer_map(["coarse"]),
                lambda: dialogue_gate("c", observers="owner")):
            with self.assertRaises(ValueError):
                fn()
        self.assertEqual(classify_layer(
            "x", 3, 3, disappeared_with_regime="no")["class"],
            "undecided")
        # normal shapes unchanged
        self.assertEqual(coverage(
            [{"observers": ["owner"]}])["fraction"], 1.0)
        self.assertTrue(observe(
            "t", "owner", 100, 90, value="high",
            evidence="e")["claim_allowed"])

if __name__ == "__main__":
    unittest.main()
