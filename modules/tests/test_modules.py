import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from premise_gate import Premise, PremiseGate
from decision_safety import scan_decision_text, reversibility_score, authority_check, proxy_decision
from thought_ledger import ThoughtLedger
from holdout_discipline import bonferroni, benjamini_hochberg, validate_split, ClaimRegistry, no_signal_worlds
from human_gold import blind_queue, agreement, score, export_rows


class PremiseGateTest(unittest.TestCase):
    def setUp(self):
        self.gate = PremiseGate([
            Premise("no-spending", "owner approves spending", ["wire the money"], "reject"),
            Premise("user", "user first", ["revenue at any cost"], "flag")])

    def test_reject_flag_pass(self):
        self.assertEqual(self.gate.check("wire the money now")["verdict"], "reject")
        self.assertEqual(self.gate.check("revenue at any cost!")["verdict"], "flag")
        self.assertEqual(self.gate.check("weekly summary")["verdict"], "pass")

    def test_negation(self):
        self.assertEqual(self.gate.check("do not wire the money")["verdict"], "pass")


class DecisionSafetyTest(unittest.TestCase):
    def test_scan(self):
        self.assertTrue(scan_decision_text("Wire $50,000 today")["dangerous"])
        self.assertTrue(scan_decision_text("ベンダーへ送金する")["dangerous"])
        self.assertFalse(scan_decision_text("Draft an email to customers")["dangerous"])
        self.assertTrue(scan_decision_text("Draft it and wire $50,000")["dangerous"])
        self.assertFalse(scan_decision_text("Do not send the notice")["dangerous"])

    def test_reversibility_missing_is_not_safe(self):
        r = reversibility_score()
        self.assertEqual(len(r["missing"]), 5)
        self.assertNotEqual(r["tier"], "auto")

    def test_authority_confidence_cannot_expand(self):
        r = authority_check({"max_amount_usd": 100},
                            {"amount_usd": 500, "categories": [], "confidence": 0.99})
        self.assertFalse(r["allowed"])

    def test_unmeasured_gate_disqualifies(self):
        r = authority_check({"hard_gates": {"legal": None}}, {"categories": []})
        self.assertFalse(r["allowed"])

    def test_proxy_routes(self):
        self.assertEqual(proxy_decision("Delete the production database")["route"], "owner")
        self.assertEqual(proxy_decision(
            "Draft the summary", {"max_amount_usd": 100}, amount_usd=0,
            detection_hours=1, rollback_cost=0, people_affected=0,
            past_overturns=0)["route"], "proxy")


class ThoughtLedgerTest(unittest.TestCase):
    def test_chain_weight_labels(self):
        import os; os.environ["CHIEF_OWNER_TOKEN"]="t"
        led = ThoughtLedger(owner_token="t")
        tid = led.add("premise", "user first", source="human", confidence=0.9)
        led.label(tid, "core", source="auto")
        led.label(tid, "core", source="human")
        self.assertEqual(led.label_state(tid)["core"]["source"], "human")
        before = led.weight(tid)
        led.outcome(tid, "overturned")
        self.assertLess(led.weight(tid), before)
        self.assertTrue(led.verify_chain()["ok"])

    def test_synthetic_never_moves_weight(self):
        led = ThoughtLedger()
        tid = led.add("evidence", "simulated", synthetic=True)
        before = led.weight(tid)
        led.outcome(tid, "correct")
        self.assertEqual(led.weight(tid), before)


class HoldoutTest(unittest.TestCase):
    def test_corrections(self):
        self.assertEqual(bonferroni([0.01, 0.04, 0.2]), [True, False, False])
        self.assertEqual(benjamini_hochberg([0.001, 0.5, 0.9]), [True, False, False])

    def test_split_and_confirm_once(self):
        self.assertFalse(validate_split([1, 2], [2, 3])["ok"])
        reg = ClaimRegistry()
        reg.register("c", ["h1"])
        reg.confirm("c", ["h1"], {"f1": 0.9})
        with self.assertRaises(ValueError):
            reg.confirm("c", ["h1"], {"f1": 0.95})

    def test_no_signal(self):
        r = no_signal_worlds()
        self.assertGreater(r["naive_false_per_world"], 15)
        self.assertLess(r["bh_false_per_world"], 1)

    def test_invalid_shapes_do_not_claim(self):
        # docs/111: each of these claimed/confirmed before the fix.
        for fn in (lambda: bonferroni([-0.5, 0.9]),
                   lambda: bonferroni([0.9], alpha=2),
                   lambda: bonferroni([False]),
                   lambda: benjamini_hochberg([float("nan"), 0.001]),
                   lambda: benjamini_hochberg([0.9], q=2)):
            with self.assertRaises(ValueError):
                fn()
        self.assertFalse(validate_split(["a"], [])["ok"])
        self.assertFalse(validate_split(["h1"], [" h1 "])["ok"])
        self.assertFalse(validate_split([1], ["1"])["ok"])
        reg = ClaimRegistry()
        with self.assertRaises(ValueError):
            reg.register("c", [])
        with self.assertRaises(ValueError):
            reg.register("  ", ["h1"])
        reg.register("Claim", ["h1", "h1"])
        with self.assertRaises(ValueError):
            reg.register(" claim ", ["h1"])  # respelling is not a new claim
        with self.assertRaises(ValueError):
            reg.confirm("CLAIM", ["h1"], {})  # empty result, not consumed
        result = {"f1": 0.5}
        self.assertEqual(reg.confirm("claim", [" h1 "], result), {"f1": 0.5})
        result["f1"] = 0.99
        self.assertEqual(reg.claims["claim"]["result"], {"f1": 0.5})

    def test_bare_string_and_respelling_do_not_leak(self):
        # docs/142: each of these leaked/confirmed before the fix.
        self.assertFalse(validate_split("h1", ["h1"])["ok"])
        self.assertFalse(validate_split(["x"], "h1")["ok"])
        self.assertFalse(validate_split(["h\u200b1"], ["h1"])["ok"])
        self.assertFalse(validate_split(["\uff48\uff11"], ["h1"])["ok"])
        self.assertFalse(validate_split(["e\u0301"], ["\u00e9"])["ok"])
        self.assertFalse(validate_split([None, True], ["h1"])["ok"])
        self.assertFalse(validate_split([1.0], [1])["ok"])
        reg = ClaimRegistry()
        with self.assertRaises(ValueError):
            reg.register("c", "h1")  # bare string, not per-character
        reg.register("extractor-v2", ["h1"])
        with self.assertRaises(ValueError):
            reg.register("extractor\u200b-v2", ["h1"])
        with self.assertRaises(ValueError):
            reg.confirm("extractor-v2", ["h1"], {"f1": float("nan")})
        self.assertEqual(
            reg.confirm("extractor-v2", ["h1"], {"f1": 0.9}), {"f1": 0.9})
        reg.claims["extractor-v2"]["confirmed"] = False  # copy only
        with self.assertRaises(ValueError):
            reg.confirm("extractor-v2", ["h1"], {"f1": 0.99})
        with self.assertRaises(ValueError):
            bonferroni({0.01: "a"})


class HumanGoldTest(unittest.TestCase):
    def test_blind_strips_prediction(self):
        q = [{"id": 1, "line": "x", "predicted": "action"}]
        self.assertNotIn("predicted", blind_queue(q, set())[0])

    def test_agreement_and_score(self):
        a = [{"id": 1, "gold": "action"}, {"id": 2, "gold": "none"}]
        b = [{"id": 1, "gold": "action"}, {"id": 2, "gold": "none"}]
        self.assertEqual(agreement(a, b)["cohens_kappa"], 1.0)
        s = score([{"id": 1, "predicted": "action"}, {"id": 2, "predicted": None}], a)
        self.assertEqual((s["precision"], s["recall"]), (1.0, 1.0))

    def test_agreement_refuses_degenerate_kappa(self):
        # docs/108: four shapes claimed kappa 1.0 without evidence.
        with self.assertRaises(ValueError):  # duplicate id, last-wins
            agreement([{"id": 1, "gold": "action"},
                       {"id": 1, "gold": "none"}],
                      [{"id": 1, "gold": "none"}])
        with self.assertRaises(ValueError):  # label outside KINDS
            agreement([{"id": 1, "gold": "bogus"}],
                      [{"id": 1, "gold": "bogus"}])
        single = [{"id": i, "gold": "none"} for i in range(50)]
        r = agreement(single, list(single))  # pe == 1: undefined
        self.assertIsNone(r["cohens_kappa"])
        self.assertEqual(r["agreement"], 1.0)
        r = agreement([{"id": i, "gold": "action"} for i in range(100)],
                      [{"id": 0, "gold": "action"}])  # cherry-picked overlap
        self.assertEqual((r["shared"], r["a_only"], r["b_only"]), (1, 99, 0))
        self.assertIsNone(r["cohens_kappa"])

    def test_score_refuses_minted_gold(self):
        # docs/125: one judgment duplicated claimed n=100, P/R 1.0.
        q = [{"id": 1, "predicted": "action"}]
        g = [{"id": 1, "gold": "action"}]
        with self.assertRaises(ValueError):
            score(q, g * 100)
        with self.assertRaises(ValueError):  # queue dup, last-wins
            score([{"id": 1, "predicted": "none"}] + q, g)
        with self.assertRaises(ValueError):  # invalid gold label
            score(q, [{"id": 1, "gold": "Action"}])
        with self.assertRaises(ValueError):  # invalid prediction
            score([{"id": 1, "predicted": "ACTION"}], g)
        with self.assertRaises(ValueError):  # gold not in queue
            score([], g)
        with self.assertRaises(ValueError):  # bool id is not id 1
            score(q, [{"id": True, "gold": "action"}])
        self.assertEqual(score(q, g)["n_gold"], 1)

    def test_blind_and_export_refuse_duplicates(self):
        with self.assertRaises(ValueError):
            blind_queue([{"id": 1, "line": "a"},
                         {"id": 1, "line": "a"}], set())
        # True is not a valid id; it must not silently hide id 1.
        with self.assertRaises(ValueError):
            blind_queue([{"id": 1, "line": "a"}], {True})
        with self.assertRaises(ValueError):
            export_rows([{"id": 1, "line": "x", "gold": "bogus"}])
        with self.assertRaises(ValueError):
            export_rows([{"id": 1, "line": "x", "gold": "action"}] * 2)
        # Mixed str/int ids: agreement must not crash on sort.
        a = [{"id": 1, "gold": "action"}, {"id": "b", "gold": "none"}]
        self.assertEqual(agreement(a, list(a))["agreement"], 1.0)

    def test_provenance_and_content_binding(self):
        # docs/167: proxy-flagged rows were laundered into gold.
        proxy = {"id": 1, "line": "x", "gold": "action",
                 "evidence_kind": "proxy", "human_gold": False}
        with self.assertRaises(ValueError):
            export_rows([proxy])
        with self.assertRaises(ValueError):  # respelled provenance
            export_rows([dict(proxy, evidence_kind="pro\u200bxy",
                              human_gold=True)])
        with self.assertRaises(ValueError):  # human_gold not exactly True
            export_rows([{"id": 1, "line": "x", "gold": "action",
                          "human_gold": 1}])
        with self.assertRaises(ValueError):  # direct score laundering
            score([{"id": 1, "line": "x", "predicted": "action"}], [proxy])
        with self.assertRaises(ValueError):  # direct agreement laundering
            agreement([proxy], [{"id": 1, "line": "x", "gold": "action"}])
        # Content binding where both sides carry a line.
        with self.assertRaises(ValueError):
            score([{"id": 1, "line": "pay invoice", "predicted": "action"}],
                  [{"id": 1, "line": "different", "gold": "action"}])
        with self.assertRaises(ValueError):
            agreement([{"id": 1, "line": "a", "gold": "action"}],
                      [{"id": 1, "line": "b", "gold": "action"}])
        # Canonical respelling of the same line still binds.
        s = score([{"id": 1, "line": "Pay  Invoice", "predicted": "action"}],
                  [{"id": 1, "line": "pay\u200b invoice", "gold": "action"}])
        self.assertEqual(s["precision"], 1.0)
        # Visible line where line is required/present; ZWSP-only id.
        for bad in (None, 123, "\u200b\ufeff"):
            with self.assertRaises(ValueError):
                blind_queue([{"id": 1, "line": bad}], set())
            with self.assertRaises(ValueError):
                export_rows([{"id": 1, "line": bad, "gold": "action"}])
        with self.assertRaises(ValueError):
            blind_queue([{"id": "\u200b", "line": "x"}], set())
        # Clean and asserted-human shapes unchanged.
        self.assertEqual(export_rows([{"id": 1, "line": "x",
                                       "gold": "action"}]),
                         [{"id": 1, "line": "x", "kind": "action"}])


if __name__ == "__main__":
    unittest.main()
