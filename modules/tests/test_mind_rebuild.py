import unittest
from modules.mind_rebuild import (CORPUS, LAYER_SOURCES,
    HORIZONTAL_SOURCES, PROOF, layer_reading, self_dialogue,
    rebuild_plan, degrees, PREMISE_FATES)

class TestMindRebuild(unittest.TestCase):
    def test_shape(self):
        self.assertEqual(len(LAYER_SOURCES), 14)
        self.assertEqual(len(HORIZONTAL_SOURCES), 10)
        self.assertEqual(CORPUS["drive_md"]["files"], 199)
        self.assertEqual(CORPUS["vault"]["files"], 56)
    def test_every_layer_corpus_fed(self):
        for sub, (sources, fields) in LAYER_SOURCES.items():
            self.assertTrue(sources, sub)
            for s in sources: self.assertIn(s, CORPUS)
    def test_reading_evidence_required(self):
        with self.assertRaises(ValueError):
            layer_reading("inference", 0.5)
        r = layer_reading("episodic_recall", 0.6, "vault+logs recall")
        self.assertGreater(r["credibility"], 0)
        self.assertFalse(r["felt"]); self.assertFalse(r["conscious"])
        self.assertIsNone(layer_reading("inference")["value"])
    def test_self_dialogue_gate(self):
        bad = self_dialogue("claim")
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["status"], "hypothesis")
        good = self_dialogue("claim", evidence="logs", premise_fate="survived",
            counterargument="minority view", credibility=0.9,
            cost_risk_time={"cost": 1, "risk": 0.2, "time_estimate": 5},
            owner_value_ref="owner stated")
        self.assertTrue(good["passed"])
        self.assertLessEqual(good["claim_strength_cap"], PROOF)
        speakers = {t[0] for t in good["turns"]}
        self.assertEqual(speakers, {"metacognition", "ego"})
    def test_plan_and_degrees(self):
        p = rebuild_plan("rebuild")
        self.assertEqual(p["proof_cap"], 0.31)
        self.assertEqual(len(p["vertical14_sources"]), 14)
        d = degrees()
        self.assertEqual((d["soul"], d["vessel"], d["proof"]), (81, 90, 31))
        self.assertTrue(PREMISE_FATES["fallen"])
    def test_gate_and_registry_integrity(self):
        # docs/141: blank fields / bool / NaN were conclusion-eligible
        bad = self_dialogue("  ", evidence=" ", premise_fate="survived",
            counterargument=" ", credibility=True,
            cost_risk_time={"cost": float("nan"), "risk": -1,
                            "time_estimate": "soon"},
            owner_value_ref=" ")
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["claim_strength_cap"], 0.0)
        malformed = self_dialogue("c", evidence="e",
            premise_fate="survived", counterargument="x",
            credibility="high", cost_risk_time="x", owner_value_ref="v")
        self.assertEqual(malformed["missing"],
                         ["credibility", "cost_risk_time"])
        with self.assertRaises(ValueError):
            layer_reading("belief_prior", 1, " ")
        with self.assertRaises(ValueError):
            layer_reading(["x"])
        with self.assertRaises(ValueError):
            layer_reading("self_model", float("nan"), "e")
        with self.assertRaises(TypeError):
            CORPUS["memory"]["credibility"] = 1.0
        r = layer_reading("belief_prior", 1, "e")
        r["sources"].append("media")
        self.assertNotIn("media", LAYER_SOURCES["belief_prior"])
        plan = rebuild_plan("t")
        plan["corpus"]["memory"]["credibility"] = 0.0
        self.assertEqual(CORPUS["memory"]["credibility"], 0.9)
        d = degrees()
        self.assertEqual(d["external"], "20-40")
        self.assertNotIn("set", d)
if __name__ == "__main__":
    unittest.main()
