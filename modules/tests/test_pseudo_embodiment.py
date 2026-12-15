import unittest
from modules.pseudo_embodiment import (PseudoBody, PseudoEmotion,
    PseudoUnconscious, OwnerLink, layer_map, LAYERS)

class T(unittest.TestCase):
    def test_body(self):
        b = PseudoBody(); r = b.sense(queue_depth=50, context_saturation=1.0)
        self.assertFalse(r.felt); self.assertFalse(r.conscious)
        self.assertGreater(r.fatigue_proxy, 0.3)
        self.assertEqual(b.gate(r, "spending")["decision"], "owner")
        b.budget_used = 1.0
        self.assertIn(b.gate(b.sense(), "deep")["decision"], ("defer", "shorten"))
    def test_emotion(self):
        e = PseudoEmotion(); self.assertIsNone(e.state()["valence"])
        e.observe(-0.9, 0.95, "observable", "tone shift")
        self.assertEqual(e.gate(e.state(), "decision")["decision"], "defer")
        self.assertEqual(e.gate(e.state(), "spending")["decision"], "owner")
        e.correct(0.2, 0.3); s = e.state()
        self.assertEqual(s["source"], "owner_correction"); self.assertFalse(s["felt"])
        with self.assertRaises(ValueError): e.observe(0, 0, "observable", "")
    def test_unconscious(self):
        u = PseudoUnconscious()
        for _ in range(5): u.record_episode("x", ["queue", "batch"], outcome="success")
        u.incubate("queue stuck", ["queue"]); hyps = []
        for _ in range(4): hyps = u.replay()
        self.assertTrue(hyps)
        self.assertTrue(all(h["status"] == "hypothesis_only" for h in hyps))
        self.assertTrue(all("evidence" in h["return_gate"] for h in hyps))
        u.implicit_update("p", 0.9); u.implicit_update("p", -0.2, owner_corrected=True)
        self.assertEqual(u.implicit["p"], -0.2)
    def test_owner_link(self):
        link = OwnerLink(values=["vision"])
        self.assertEqual(link.predict_preference("style")["status"], "unmeasured")
        link.learn_preference("style", "bullets"); link.learn_preference("style", "bullets")
        p = link.predict_preference("style")
        self.assertEqual(p["value"], "bullets"); self.assertGreater(p["credibility"], 0.5)
        link.correct("style", "voice")
        self.assertEqual(link.predict_preference("style")["value"], "voice")
        with self.assertRaises(ValueError): link.learn_preference("religion", "x")
        s = link.link_strength()
        self.assertFalse(s["conscious_claim"]); self.assertIn("spending", s["hard_stops"])
    def test_layers(self):
        self.assertEqual(list(layer_map().keys()), LAYERS); self.assertEqual(len(LAYERS), 7)

if __name__ == "__main__": unittest.main()

class Integrity(unittest.TestCase):
    def test_hard_stop_respelling_and_nan_fail_closed(self):
        import math
        b = PseudoBody(); r = b.sense()
        for ak in (" Spending ", "SPENDING", "external sending",
                   "ｅｘｔｅｒｎａｌ＿ｓｅｎｄｉｎｇ", "spend\u200bing"):
            self.assertEqual(b.gate(r, ak)["decision"], "owner", ak)
            self.assertEqual(PseudoEmotion().gate(
                {"valence": 0, "arousal": 0}, ak)["decision"], "owner", ak)
        r.resource_state = math.nan
        self.assertEqual(b.gate(r, "deep")["decision"], "defer")
        with self.assertRaises(ValueError): PseudoBody(budget_total=math.nan)
        with self.assertRaises(ValueError): b.sense(queue_depth=math.nan)
    def test_nan_is_unmeasured_not_maximal(self):
        import math
        e = PseudoEmotion()
        with self.assertRaises(ValueError):
            e.observe(math.nan, math.nan, "observable", "sig",
                      confidence=math.nan)
        with self.assertRaises(ValueError): PseudoEmotion(half_life_s=0)
        with self.assertRaises(ValueError): PseudoEmotion(half_life_s=-1)
        u = PseudoUnconscious()
        with self.assertRaises(ValueError): u.associate("a", "b", math.nan)
        with self.assertRaises(ValueError): PseudoUnconscious(-1)
        with self.assertRaises(ValueError): u.incubate("p", "queue")
    def test_sensitive_respelling_refused(self):
        link = OwnerLink()
        for k in (" race ", "mental-health", "mental health",
                  "ｍｅｎｔａｌ＿ｈｅａｌｔｈ", "ra\u200bce"):
            with self.assertRaises(ValueError): link.learn_preference(k, "x")
        link.learn_preference("Report Style", "bullets")
        self.assertEqual(link.predict_preference("report-style")["value"],
                         "bullets")
        with self.assertRaises(ValueError): link.observe_rhythm(24)
