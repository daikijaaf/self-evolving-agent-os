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

    def test_invisible_only_text_and_label_refused(self):
        led = ThoughtLedger()
        with self.assertRaises(ValueError):
            led.add("premise", "\u200b\ufeff")
        tid = led.add("premise", "\u200bvisible\ufeff")
        with self.assertRaises(ValueError):
            led.label(tid, "\u200b\ufeff")
        self.assertEqual(led.stats()["total"], 1)

    def test_outcome_replay_respellings_are_not_new_evidence(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x", confidence=0.5)
        self.assertTrue(led.outcome(tid, "correct", detail="evidence A"))
        after = led.weight(tid)
        for respelled in ("evidence a", "evidence  A", "evidence\u200b A",
                          "evidence\u00a0A", "evidence\u3000a",
                          "\uff45vidence a"):
            self.assertFalse(led.outcome(tid, "correct", detail=respelled))
        self.assertEqual(led.weight(tid), after)
        # Hyphen is preserved identity, not merged (undecided):
        # "evidence-A" remains a distinct detail.
        self.assertTrue(led.outcome(tid, "correct", detail="evidence-A"))

    def test_empty_detail_valid_and_dedupes_blank_respellings(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x", confidence=0.5)
        self.assertTrue(led.outcome(tid, "correct"))
        self.assertFalse(led.outcome(tid, "correct", detail="  "))
        self.assertFalse(led.outcome(tid, "correct", detail="\u200b"))

    def test_label_respellings_are_one_vote(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x")
        led.label(tid, "user first")
        for respelled in ("USER  FIRST", "user\u200bfirst",
                          "user\u3000first", " user first "):
            led.label(tid, respelled)
        self.assertEqual(list(led.label_state(tid)), ["userfirst"])
        # Legacy row stored pre-canonicalization still blocks a
        # respelled second vote from the same source.
        led.db.execute("INSERT INTO labels VALUES(?,?,?,?)",
                       (tid, "Legacy  Vote", "supervisor", 0.7))
        led.db.commit()
        led.label(tid, "legacy vote", source="supervisor")
        rows = led.db.execute(
            "SELECT COUNT(*) c FROM labels WHERE thought_id=?"
            " AND source='supervisor'", (tid,)).fetchone()
        self.assertEqual(rows["c"], 1)

    def test_chain_binds_confidence_and_synthetic(self):
        led = ThoughtLedger()
        tid = led.add("premise", "x", confidence=0.5)
        self.assertTrue(led.verify_chain()["ok"])
        led.db.execute("UPDATE thoughts SET confidence=0.99 WHERE id=?", (tid,))
        led.db.commit()
        self.assertFalse(led.verify_chain()["ok"])


if __name__ == "__main__":
    unittest.main()
