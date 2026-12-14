import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from thought_ledger import ThoughtLedger


class ThoughtLedgerIntegrityTest(unittest.TestCase):
    def test_invalid_confidence_refused(self):
        led = ThoughtLedger()
        for bad in (float("nan"), float("inf"), 2, -1, True, "0.9", None):
            with self.assertRaises(ValueError):
                led.add("premise", "x", confidence=bad)
        self.assertEqual(led.stats()["total"], 0)

    def test_source_canonical_and_gated(self):
        led = ThoughtLedger()
        for spelled in ("Human", " human ", "OWNER", "manual"):
            with self.assertRaises(PermissionError):
                led.add("premise", "x", source=spelled)
        with self.assertRaises(ValueError):
            led.add("premise", "x", source="claude")
        tid = led.add("premise", "x", source=" Supervisor ", confidence=1.0)
        self.assertEqual(led.weight(tid), 0.8)

    def test_blank_text_label_and_synthetic_shape(self):
        led = ThoughtLedger()
        tid = led.add(" Premise ", "x")
        with self.assertRaises(ValueError):
            led.add("premise", "  ")
        with self.assertRaises(ValueError):
            led.add("premise", "x", synthetic="no")
        with self.assertRaises(ValueError):
            led.label(tid, "  ")
        with self.assertRaises(ValueError):
            led.label(tid, "core", confidence=float("inf"))

    def test_label_orphan_and_one_source_one_vote(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x")
        with self.assertRaises(KeyError):
            led.label(999, "ghost")
        led.label(tid, "User-First")
        led.label(tid, " user-first ")
        self.assertEqual(list(led.label_state(tid)), ["user-first"])

    def test_outcome_replay_is_not_new_evidence(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x", confidence=0.5)
        self.assertTrue(led.outcome(tid, " Correct "))
        after = led.weight(tid)
        self.assertFalse(led.outcome(tid, "correct"))
        self.assertEqual(led.weight(tid), after)
        with self.assertRaises(ValueError):
            led.outcome(True, "correct")

    def test_chain_binds_confidence_and_synthetic(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x", confidence=0.5)
        self.assertTrue(led.verify_chain()["ok"])
        led.db.execute("UPDATE thoughts SET confidence=0.99 WHERE id=?", (tid,))
        led.db.commit()
        self.assertFalse(led.verify_chain()["ok"])


if __name__ == "__main__":
    unittest.main()
