import unittest
from modules.inventory import (classify_application, cycle_accounting,
                               ledger_summary)

GOOD = {"judgment_id": "j1", "constant": "user",
        "author_family": "self", "applier_family": "external",
        "verifier_family": "human", "origin_situation": "chat-a",
        "applied_situation": "chat-b", "outcome": "correct"}


class TestInventory(unittest.TestCase):
    def test_third_party_application_is_inventory(self):
        self.assertEqual(classify_application(GOOD)["status"], "inventory")

    def test_no_constant_is_detached(self):
        e = dict(GOOD, constant=None)
        self.assertEqual(classify_application(e)["status"], "detached")

    def test_same_family_is_record_only(self):
        r = classify_application(dict(GOOD, applier_family="self"))
        self.assertEqual(r["status"], "record_only")
        self.assertTrue(any("correlated" in x for x in r["reasons"]))

    def test_owner_application_is_not_inventory(self):
        e = dict(GOOD, applier_family="owner")
        self.assertEqual(classify_application(e)["status"], "record_only")

    def test_circular_verification_is_record_only(self):
        e = dict(GOOD, verifier_family="external")
        self.assertEqual(classify_application(e)["status"], "record_only")

    def test_same_situation_and_unknown_outcome(self):
        self.assertEqual(classify_application(
            dict(GOOD, applied_situation="chat-a"))["status"],
            "record_only")
        self.assertEqual(classify_application(
            dict(GOOD, outcome="unknown"))["status"], "record_only")

    def test_summary_unmeasured_owner_time_is_none(self):
        s = ledger_summary([GOOD, dict(GOOD, constant=None)])
        self.assertEqual((s["inventory"], s["detached"]), (1, 1))
        self.assertEqual(s["inventory_by_constant"]["user"], 1)
        self.assertIsNone(s["owner_minutes_total"])  # unmeasured, not 0
        self.assertEqual(s["proof"], 0.31)

    def test_summary_measured_owner_time(self):
        s = ledger_summary([dict(GOOD, owner_minutes=5,
                                 owner_minutes_saved_measured=20)])
        self.assertEqual(s["owner_minutes_total"], 5)
        self.assertEqual(s["owner_minutes_saved_measured"], 20)

    def test_cycle_without_inventory_or_hole_is_detached(self):
        r = cycle_accounting({"constant": "user", "owner_minutes": 0})
        self.assertEqual(r["status"], "detached")

    def test_cycle_accounted_and_queue_needs_why_owner(self):
        r = cycle_accounting({
            "constant": "user", "proof_hole": "inventory unmeasured",
            "owner_minutes": 0,
            "queue_additions": [{"item": "confirm unit",
                                 "why_owner": "constructed definition"}]})
        self.assertEqual(r["status"], "accounted")
        self.assertEqual(r["rejected_queue"], [])
        r2 = cycle_accounting({
            "constant": "user", "inventory_units": 1,
            "queue_additions": [{"item": "vague"}]})
        self.assertEqual(r2["status"], "detached")
        self.assertEqual(r2["rejected_queue"], ["vague"])
        self.assertIsNone(r2["owner_minutes"])
        self.assertFalse(r2["owner_time_measured"])


if __name__ == "__main__":
    unittest.main()
