import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chief import psych

class PsychTest(unittest.TestCase):
    def test_taxonomy_coverage(self):
        self.assertEqual(len(psych.TAXONOMY), 13)
        for spec in psych.TAXONOMY.values():
            self.assertTrue(spec["variables"] and spec["signals"] and spec["interventions"])
    def test_unmeasured_not_defaulted(self):
        led = psych.PsychLedger()
        cov = led.coverage()
        self.assertEqual(cov["measured"], 0)
        self.assertGreater(cov["variables"], 50)
    def test_signal_required_and_sensitive_refused(self):
        led = psych.PsychLedger()
        with self.assertRaises(ValueError):
            led.observe("fatigue_energy", "fatigue", 0.8, signal="")
        with self.assertRaises(ValueError):
            psych.validate_variable("emotion_affect", "mental_illness")
    def test_owner_correction_wins(self):
        led = psych.PsychLedger()
        led.observe("fatigue_energy", "fatigue", 0.9, source="system",
                    signal="late activity", confidence=0.9)
        led.correct("fatigue_energy", "fatigue", 0.2)
        st = led.current_state()["fatigue_energy.fatigue"]
        self.assertEqual((st["value"], st["source"]), (0.2, "owner"))
    def test_fatigue_defers_irreversible(self):
        led = psych.PsychLedger()
        led.observe("fatigue_energy", "fatigue", 0.9, source="owner",
                    signal="owner said tired", confidence=0.95)
        out = psych.proxy_psych_check(led.current_state(), "Sign the contract and wire payment")
        self.assertEqual(out["route"], "owner")
        urgent = psych.proxy_psych_check(led.current_state(), "Sign now", urgent=True)
        self.assertNotIn("defer_to_owner_rested_or_confirm_explicitly", urgent["actions"])
    def test_loss_only_framing_and_dark_pattern_refused(self):
        out = psych.proxy_psych_check({}, "You will lose everything if you wait")
        self.assertIn("reframe_with_both_gain_and_loss", out["actions"])
        with self.assertRaises(ValueError):
            psych.check_intervention("guilt")
    def test_reporter_and_premise(self):
        led = psych.PsychLedger()
        led.observe("attention", "information_overload", 0.9, source="owner",
                    signal="owner said too much", confidence=0.9)
        self.assertFalse(psych.reporter_plan(led.current_state())["send_now"])
        self.assertTrue(psych.premise_psych_check("The owner is lazy")["flagged"])
        self.assertFalse(psych.premise_psych_check("The queue has 45 items")["flagged"])
    def test_decay_to_stale(self):
        led = psych.PsychLedger()
        led.observe("motivation", "goal_clarity", 0.8, signal="restated goal",
                    confidence=0.9, ts=0)
        st = led.current_state(now=10*24*3600)["motivation.goal_clarity"]
        self.assertEqual(st["status"], "stale")

    def test_respelled_dark_pattern_and_forbidden_refused(self):
        for name in ("Guilt", " guilt ", "ｇｕｉｌｔ", "urgency pressure",
                     "hidden-default", None, "  "):
            with self.assertRaises(ValueError):
                psych.check_intervention(name)
        for var in ("mental illness", "ｉｑ", "Race"):
            with self.assertRaises(ValueError):
                psych.validate_variable("trust", var)
        with self.assertRaises((TypeError, AttributeError)):
            psych.FORBIDDEN_VARIABLES.discard("race")

    def test_malformed_observation_refused(self):
        led = psych.PsychLedger()
        for kw in ({"value": True}, {"value": "0.8"},
                   {"value": 0.9, "confidence": float("nan")},
                   {"value": 0.9, "confidence": 5},
                   {"value": 0.9, "signal": "  "},
                   {"value": 0.9, "signal": 123},
                   {"value": 0.9, "ts": float("nan")},
                   {"value": 0.9, "ts": 99999999999}):
            kw.setdefault("signal", "x")
            with self.assertRaises(ValueError):
                led.observe("fatigue_energy", "fatigue", **kw)

    def test_gate_respellings_and_urgent_shape(self):
        state = {"fatigue_energy.fatigue": {"status": "measured", "value": 0.9}}
        for text in ("Ｄｅｌｅｔｅ the account", "del\u200bete account",
                     "送信してください", "解約してください"):
            self.assertEqual(psych.proxy_psych_check(state, text)["route"],
                             "owner")
        self.assertEqual(
            psych.proxy_psych_check(state, "Delete", urgent="no")["route"],
            "owner")
        self.assertEqual(psych.proxy_psych_check(state, "")["route"], "owner")
        bad = {"fatigue_energy.fatigue":
               {"status": "Measured", "value": "high"}}
        self.assertEqual(psych.proxy_psych_check(bad, "Delete")["route"],
                         "owner")
        self.assertFalse(psych.reporter_plan(state, urgent="no")["send_now"])
        self.assertTrue(
            psych.premise_psych_check("ｏｗｎｅｒ ｉｓ ｔｉｒｅｄ")["flagged"])

    def test_stale_correction_releases_fresh_observation(self):
        led = psych.PsychLedger()
        led.observe("fatigue_energy", "fatigue", 0.1, source="owner",
                    signal="correction", confidence=1.0, ts=1000)
        led.observe("fatigue_energy", "fatigue", 0.95, source="observed",
                    signal="later", confidence=0.9, ts=1000 + 86400 * 30)
        st = led.current_state(now=1000 + 86400 * 30 + 3600)[
            "fatigue_energy.fatigue"]
        self.assertEqual((st["value"], st["status"]), (0.95, "measured"))
        with self.assertRaises(ValueError):
            led.current_state(half_life_hours=0)

if __name__ == "__main__":
    unittest.main()
