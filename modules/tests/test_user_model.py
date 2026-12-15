import sys, time, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import user_model as um

class UserModelTest(unittest.TestCase):
    def test_below_threshold_value_withheld(self):
        m = um.UserModel()
        m.observe("u1", "shoe_size", "27", confidence=0.3)
        m.observe("u1", "top_size", "M", confidence=0.88)
        st = m.state("u1")
        self.assertEqual(st["stated"]["top_size"]["value"], "M")
        self.assertEqual(st["below_threshold"], ["shoe_size"])
        self.assertNotIn("27", str(st))

    def test_event_window_never_overwrites_yearly(self):
        m = um.UserModel()
        m.observe("u1", "price_band", "6000-9000", confidence=0.92)
        m.observe("u1", "price_band", "28000-48000", confidence=0.8,
                  window="event", note="wedding in June")
        self.assertEqual(m.state("u1", "yearly")["stated"]["price_band"]["value"],
                         "6000-9000")
        eff = m.effective("u1", "price_band")
        self.assertEqual((eff["value"], eff["window"]), ("28000-48000", "event"))

    def test_session_beats_event_and_decay_expires_it(self):
        m = um.UserModel()
        now = time.time()
        m.observe("u1", "price_band", "6000-9000", confidence=0.92, ts=now)
        m.observe("u1", "price_band", "36000", confidence=0.9,
                  window="session", ts=now)
        self.assertEqual(m.effective("u1", "price_band", now=now)["window"],
                         "session")
        later = now + 10 * 3600  # session half-life 1h: long decayed
        eff = m.effective("u1", "price_band", now=later)
        self.assertEqual((eff["value"], eff["window"]), ("6000-9000", "yearly"))

    def test_unmeasured_not_defaulted(self):
        m = um.UserModel()
        self.assertEqual(m.effective("u1", "price_band")["status"], "unmeasured")
        self.assertEqual(m.coverage("u1")["attributes"], 0)

    def test_owner_correction_wins(self):
        m = um.UserModel()
        m.observe("u1", "fit", "slim", confidence=0.95)
        m.correct("u1", "fit", "oversized")
        m.observe("u1", "fit", "slim", confidence=0.99)
        st = m.state("u1")["stated"]["fit"]
        self.assertEqual((st["value"], st["source"]), ("oversized", "owner"))

    def test_identity_alias_one_person(self):
        m = um.UserModel()
        m.link_identity("u1", "phone-123")
        m.observe("phone-123", "top_size", "M", confidence=0.9)
        self.assertIn("top_size", m.state("u1")["stated"])

    def test_sensitive_and_malformed_refused(self):
        m = um.UserModel()
        for attr in ("religion", "Ｒｅｌｉｇｉｏｎ", "health"):
            with self.assertRaises(ValueError):
                m.observe("u1", attr, "x", confidence=0.9)
        for conf in (float("nan"), float("inf"), True, 1.5, -0.1, "0.9"):
            with self.assertRaises(ValueError):
                m.observe("u1", "fit", "M", confidence=conf)
        with self.assertRaises(ValueError):
            m.observe("u1", "fit", "M", confidence=0.9, ts=time.time() + 9999)
        with self.assertRaises(ValueError):
            m.observe("u1", "fit", "M", confidence=0.9, window="weekly")
        with self.assertRaises(ValueError):
            m.observe("u1", "fit", "  ", confidence=0.9)

    def test_decision_trace_requires_connected_whys(self):
        t = um.DecisionTrace("u1", ["needs formal wear", "wedding in June"],
                             "bought suit")
        self.assertEqual(len(t.whys), 2)
        for bad in ([], ["ok", " "], "not-a-list"):
            with self.assertRaises(ValueError):
                um.DecisionTrace("u1", bad, "bought suit")

    def test_user_intelligence_patterns_need_support(self):
        ui = um.UserIntelligence()
        ui.add(um.DecisionTrace("u1", ["price fits band"], "bought A"))
        ui.add(um.DecisionTrace("u1", ["price fits band", "fast delivery"],
                                "bought B"))
        ui.add(um.DecisionTrace("u2", ["price fits band"], "bought C"))
        pats = ui.patterns("u1")
        self.assertEqual(pats, [{"why": "price fits band", "support": 2}])

    def test_context_graph_support_floor(self):
        m = um.UserModel()
        for u in ("u1", "u2"):
            m.observe(u, "fit", "oversized", confidence=0.9)
            m.observe(u, "top_size", "M", confidence=0.9)
        self.assertEqual(um.ContextGraph(m).associations(), [])  # support 2 < 3
        m.observe("u3", "fit", "oversized", confidence=0.9)
        m.observe("u3", "top_size", "M", confidence=0.9)
        assoc = um.ContextGraph(m).associations()
        self.assertEqual(len(assoc), 1)
        self.assertEqual(assoc[0]["support_users"], 3)
        self.assertEqual(assoc[0]["status"], "candidate")

    def test_graph_ignores_below_threshold(self):
        m = um.UserModel()
        for u in ("u1", "u2", "u3"):
            m.observe(u, "fit", "oversized", confidence=0.9)
            m.observe(u, "shoe_size", "27", confidence=0.2)
        self.assertEqual(um.ContextGraph(m).associations(), [])

if __name__ == "__main__":
    unittest.main()

class UserModelIntegrityTest(unittest.TestCase):
    def test_sensitive_separator_and_segment_evasion_refused(self):
        m = um.UserModel()
        for attr in ("mental-health", "health_status", "user_health",
                     "political opinions", "religious-belief",
                     "mental_health_score"):
            with self.assertRaises(ValueError):
                m.observe("u1", attr, "x", confidence=0.9)
        # segment rule, not substring: healthcare is not health
        m.observe("u1", "healthcare_spending", "x", confidence=0.9)

    def test_owner_source_respelling_cannot_be_overwritten(self):
        m = um.UserModel()
        m.observe("u1", "price_band", "low", confidence=0.9, source="owner ")
        m.observe("u1", "price_band", "HIGH", confidence=0.9, source="system")
        self.assertEqual(m.state("u1")["stated"]["price_band"]["value"], "low")

    def test_invisible_and_nonfinite_values_refused(self):
        m = um.UserModel()
        for v in ("\u200b\ufeff", float("nan"), float("inf"), [], {}):
            with self.assertRaises(ValueError):
                m.observe("u1", "band", v, confidence=0.9)

    def test_threshold_zero_and_mutation_refused(self):
        with self.assertRaises(ValueError):
            um.UserModel(threshold=0.0)
        m = um.UserModel()
        m.observe("u1", "band", "x", confidence=0.01)
        m.threshold = 0.0
        with self.assertRaises(ValueError):
            m.state("u1")

    def test_duplicate_trace_is_not_support(self):
        ui = um.UserIntelligence()
        t = um.DecisionTrace("u1", ["Price"], "buy")
        ui.add(t); ui.add(t)
        self.assertEqual(ui.patterns("u1"), [])
        for ms in (0, 1, True, "2"):
            with self.assertRaises(ValueError):
                ui.patterns("u1", min_support=ms)

    def test_graph_unknown_window_refused_not_empty(self):
        with self.assertRaises(ValueError):
            um.ContextGraph(um.UserModel()).associations(window="weekly")
