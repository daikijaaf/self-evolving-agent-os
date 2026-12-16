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

    def test_canonical_identity_evasions_are_record_only(self):
        # docs/109 measured shapes, all previously "inventory".
        for override in ({"author_family": None},
                         {"judgment_id": None},
                         {"applier_family": "Self"},
                         {"applier_family": "self "},
                         {"applier_family": "Owner"},
                         {"verifier_family": " owner"},
                         {"verifier_family": "EXTERNAL"},
                         {"applied_situation": " Chat-A "}):
            self.assertEqual(classify_application(
                dict(GOOD, **override))["status"], "record_only",
                override)

    def test_duplicate_unit_and_negative_minutes(self):
        s = ledger_summary([GOOD, dict(GOOD),
                            dict(GOOD, applied_situation="chat-c",
                                 owner_minutes=-500)])
        self.assertEqual((s["inventory"], s["duplicate_units"]), (2, 1))
        self.assertIsNone(s["owner_minutes_total"])
        self.assertEqual(s["invalid_minutes"], 1)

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
            "proof_measurement": "third-party applications observed",
            "proof_falsifier": "zero observed stays unmeasured",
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


class TestHistoryBacktest(unittest.TestCase):
    def test_gate_subject_is_detached_even_if_proof_mentioned(self):
        from modules.inventory import classify_commit_subject
        self.assertEqual(
            classify_commit_subject("skill-sync x: proof held"),
            "gate_hardening_detached")

    def test_bounds_and_unclassified(self):
        from modules.inventory import history_backtest
        r = history_backtest(["skill-sync a", "proof backtest b",
                              "observer core", "random feature"])
        self.assertEqual(r["commits"], 4)
        self.assertEqual(r["detached_share_lower_bound"], 0.25)
        self.assertEqual(r["accounted_share_upper_bound"], 0.5)
        self.assertEqual(r["unclassified_unmeasured"], 1)
        self.assertEqual(r["inventory_units"], 0)
        self.assertEqual(r["proof"], 0.31)

    def test_empty_history_unmeasured(self):
        from modules.inventory import history_backtest
        r = history_backtest([])
        self.assertIsNone(r["detached_share_lower_bound"])


class TestCycleGovernor(unittest.TestCase):
    def test_gate_filler_blocked_before_work(self):
        from modules.inventory import cycle_governor
        r = cycle_governor({"constant": "user", "owner_minutes": 0})
        self.assertEqual(r["decision"], "block")

    def test_proof_hole_proposal_allowed(self):
        from modules.inventory import cycle_governor
        r = cycle_governor({"constant": "user",
                            "proof_hole": "detached share prospective",
                            "proof_measurement": "next 30 cycle statuses",
                            "proof_falsifier": "detached share not below bound",
                            "owner_minutes": 0})
        self.assertEqual(r["decision"], "allow")
        self.assertEqual(r["proof"], 0.31)

    def test_queue_without_why_owner_blocked(self):
        from modules.inventory import cycle_governor
        r = cycle_governor({"constant": "user", "inventory_units": 1,
                            "queue_additions": [{"item": "vague"}]})
        self.assertEqual(r["decision"], "block")

    def test_two_detached_stop_next_without_hole(self):
        from modules.inventory import cycle_governor
        prior = ["accounted", "detached", "detached"]
        r = cycle_governor({"constant": "user", "inventory_units": 1},
                           prior)
        self.assertEqual(r["decision"], "block")
        r2 = cycle_governor({"constant": "user",
                             "proof_hole": "named hole",
                             "proof_measurement": "before/after counts",
                             "proof_falsifier": "no measured delta"}, prior)
        self.assertEqual(r2["decision"], "allow")

    def test_naming_alone_does_not_account_or_exempt(self):
        # docs/96 loophole shapes, measured allowed before the fix.
        from modules.inventory import cycle_governor
        for proposal in ({"constant": "user", "proof_hole": "x"},
                         {"constant": "user", "inventory_units": -5},
                         {"constant": "user", "inventory_units": "yes"},
                         {"constant": "user", "inventory_units": True}):
            r = cycle_governor(proposal, ("detached", "detached"))
            self.assertEqual(r["decision"], "block", proposal)
            self.assertEqual(r["accounting"]["status"], "detached")


class TestClosureAudit(unittest.TestCase):
    P = {"constant": "user", "proof_hole": "same hole forever",
         "proof_measurement": "count x",
         "proof_falsifier": "x unchanged"}

    def test_missing_outcome_is_unclosed_not_closed(self):
        from modules.inventory import closure_audit
        for outcome in (None, {}, {"measurement_result": "x=3"},
                        {"falsifier_triggered": False},
                        {"measurement_result": " ",
                         "falsifier_triggered": False}):
            r = closure_audit(self.P, outcome)
            self.assertEqual(r["status"], "unclosed_unmeasured", outcome)
            self.assertEqual(r["proof"], 0.31)

    def test_closed_and_falsified(self):
        from modules.inventory import closure_audit
        r = closure_audit(self.P, {"measurement_result": "x 3->1",
                                   "falsifier_triggered": False})
        self.assertEqual(r["status"], "closed")
        r = closure_audit(self.P, {"measurement_result": "x unchanged",
                                   "falsifier_triggered": True})
        self.assertEqual(r["status"], "falsified")

    def test_detached_proposal_not_auditable(self):
        from modules.inventory import closure_audit
        r = closure_audit({"constant": "user", "proof_hole": "x"},
                          {"measurement_result": "done",
                           "falsifier_triggered": False})
        self.assertEqual(r["status"], "not_auditable")

    def test_unclosed_hole_cannot_repeat_as_exemption(self):
        # Measured before docs/97: identical proposal allowed 3/3
        # after two detached cycles, forever.
        from modules.inventory import closure_audit, cycle_governor
        audit = closure_audit(self.P, None)
        r = cycle_governor(self.P, ("detached", "detached"), [audit])
        self.assertEqual(r["decision"], "block")
        closed = closure_audit(self.P, {"measurement_result": "x 3->1",
                                        "falsifier_triggered": False})
        r = cycle_governor(self.P, ("detached", "detached"), [closed])
        self.assertEqual(r["decision"], "allow")

    def test_falsified_repeat_needs_new_commitment(self):
        from modules.inventory import closure_audit, cycle_governor
        audit = closure_audit(self.P, {"measurement_result": "same",
                                       "falsifier_triggered": True})
        self.assertEqual(cycle_governor(self.P, (), [audit])["decision"],
                         "block")
        changed = {**self.P, "proof_measurement": "count y instead"}
        self.assertEqual(
            cycle_governor(changed, (), [audit])["decision"], "allow")


class TestParentSubholeCap(unittest.TestCase):
    # docs/107: seven extractor sub-hole cycles (docs/100-106) each
    # closed its sub-hole while the parent stayed unmeasured.
    PARENT = "real extractor recall on new frozen human gold"

    def _prop(self, i, **kw):
        return {"constant": "user", "proof_hole": "subhole %d" % i,
                "parent_hole": self.PARENT,
                "proof_measurement": "shapes refused",
                "proof_falsifier": "shapes still score", **kw}

    def test_fourth_subhole_blocked_parent_closing_allowed(self):
        from modules.inventory import closure_audit, cycle_governor
        audits, decisions = [], []
        for i in range(7):
            prop = self._prop(i)
            decisions.append(cycle_governor(prop, (), audits)["decision"])
            audits.append(closure_audit(
                prop, {"measurement_result": "refused",
                       "falsifier_triggered": False}))
        self.assertEqual(decisions, ["allow"] * 3 + ["block"] * 4)
        self.assertEqual(cycle_governor(
            self._prop(9, closes_parent=True), (), audits)["decision"],
            "allow")
        self.assertEqual(cycle_governor(
            self._prop(9, parent_hole="another parent"), (),
            audits)["decision"], "allow")

    def test_parent_closure_reopens_subholes(self):
        from modules.inventory import closure_audit, cycle_governor
        audits = [closure_audit(
            self._prop(i), {"measurement_result": "refused",
                            "falsifier_triggered": False,
                            "parent_closed": i == 2})
            for i in range(3)]
        self.assertEqual(cycle_governor(self._prop(3), (),
                                        audits)["decision"], "allow")


class TestCanonicalIdentityIntegrity(unittest.TestCase):
    # docs/131: strip+casefold identity let zero-width/fullwidth
    # respellings evade same-family and owner checks and count
    # as inventory; NaN owner minutes summed as measured.
    BASE = {"judgment_id": "j1", "constant": "user",
            "author_family": "claude", "applier_family": "gpt",
            "verifier_family": "gemini", "origin_situation": "a",
            "applied_situation": "b", "outcome": "correct"}

    def test_respelled_identity_never_inventory(self):
        from modules.inventory import classify_application
        self.assertEqual(
            classify_application(self.BASE)["status"], "inventory")
        for mod in ({"applier_family": "claude\u200b"},
                    {"applier_family": "ｃｌａｕｄｅ"},
                    {"applier_family": "owner\u200b"},
                    {"verifier_family": "ｏｗｎｅｒ"},
                    {"applied_situation": "a\u200b"}):
            self.assertEqual(classify_application(
                {**self.BASE, **mod})["status"], "record_only", mod)

    def test_nonfinite_minutes_unmeasured(self):
        from modules.inventory import cycle_accounting, ledger_summary
        s = ledger_summary([{**self.BASE,
                             "owner_minutes": float("nan")}])
        self.assertIsNone(s["owner_minutes_total"])
        self.assertEqual(s["invalid_minutes"], 1)
        c = cycle_accounting(
            {"constant": "user", "proof_hole": "h",
             "proof_measurement": "m", "proof_falsifier": "f",
             "owner_minutes": float("inf")})
        self.assertEqual(c["status"], "detached")
        self.assertFalse(c["owner_time_measured"])

    def test_queue_shapes_and_governor_respell_blocked(self):
        from modules.inventory import cycle_accounting, cycle_governor
        ok = {"constant": "user", "proof_hole": "h",
              "proof_measurement": "m", "proof_falsifier": "f"}
        self.assertEqual(cycle_accounting(
            {**ok, "queue_additions": "ask"})["status"], "detached")
        self.assertEqual(cycle_accounting({**ok, "queue_additions": [
            {"item": "x", "why_owner": "  "}]})["status"], "detached")
        audits = [{"proof_hole": "hole",
                   "status": "unclosed_unmeasured"}]
        for hole in ("hole\u200b", "HOLE", "ｈｏｌｅ"):
            self.assertEqual(cycle_governor(
                {**ok, "proof_hole": hole},
                prior_audits=audits)["decision"], "block", hole)

    def test_malformed_rows_counted_not_crashing(self):
        # docs/136
        from modules.inventory import (closure_audit, cycle_governor,
                                       history_backtest, ledger_summary)
        s = ledger_summary(["x", 42, None, {"constant": "user"}])
        self.assertEqual((s["entries"], s["detached"]), (4, 3))
        self.assertIsNone(s["owner_minutes_total"])
        ok = {"constant": "user", "proof_hole": "h",
              "proof_measurement": "m", "proof_falsifier": "f"}
        self.assertEqual(cycle_governor(
            ok, prior_statuses=None,
            prior_audits=None)["decision"], "allow")
        h = history_backtest([42, None, "proof x"])
        self.assertEqual(h["unclassified_unmeasured"], 2)
        self.assertEqual(history_backtest(None)["commits"], 0)
        self.assertEqual(closure_audit("x")["status"],
                         "not_auditable")
        self.assertEqual(closure_audit(ok, outcome="done")["status"],
                         "unclosed_unmeasured")

    def test_invisible_commitment_text_names_nothing(self):
        # docs/166 measured shapes, all previously accounted/closed.
        from modules.inventory import closure_audit, history_backtest
        zw = "\u200b"
        bad = {"constant": "user", "proof_hole": zw,
               "proof_measurement": zw, "proof_falsifier": "\ufeff "}
        self.assertEqual(cycle_accounting(bad)["status"], "detached")
        ok = {"constant": "user", "proof_hole": "h",
              "proof_measurement": "m", "proof_falsifier": "f"}
        self.assertEqual(cycle_accounting(
            {**ok, "proof_measurement": 123})["status"], "detached")
        self.assertEqual(cycle_accounting(
            {**ok, "proof_falsifier": True})["status"], "detached")
        self.assertEqual(cycle_accounting(
            {**ok, "queue_additions": [
                {"item": "x", "why_owner": zw}]})["status"],
            "detached")
        self.assertEqual(closure_audit(
            ok, {"measurement_result": zw,
                 "falsifier_triggered": False})["status"],
            "unclosed_unmeasured")
        self.assertEqual(history_backtest(
            {"proof measured": 1})["commits"], 0)
        # Normal shapes unchanged, incl. visible text with ZWNJ.
        self.assertEqual(cycle_accounting(ok)["status"], "accounted")
        self.assertEqual(closure_audit(
            ok, {"measurement_result": "r",
                 "falsifier_triggered": False})["status"], "closed")
        self.assertEqual(cycle_accounting(
            {**ok, "proof_hole": "تست\u200cکننده"})["status"],
            "accounted")

    def test_minutes_total_overflow_is_unmeasured(self):
        # docs/166: 1e308 + 1e308 summed to inf, claimed measured.
        e = dict(GOOD, owner_minutes=1e308)
        s = ledger_summary([e, dict(e, judgment_id="j2",
                                    applied_situation="chat-c")])
        self.assertIsNone(s["owner_minutes_total"])
        s = ledger_summary([dict(GOOD, owner_minutes=60),
                            dict(GOOD, judgment_id="j2",
                                 applied_situation="chat-c",
                                 owner_minutes=30)])
        self.assertEqual(s["owner_minutes_total"], 90)
