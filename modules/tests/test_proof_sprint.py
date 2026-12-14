import os, sys, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proof_sprint import (SprintLedger, BudgetExceeded, sprint_plan,
                          run_parallel, recompute_degree, proxy_guard,
                          BASELINE)

class ProofSprintTest(unittest.TestCase):
    def test_plan_fits_15min(self):
        plan = sprint_plan()
        self.assertEqual(plan[-1]["min"], "11-15")
        self.assertEqual(len(plan), 4)

    def test_budget_hard_cap_50(self):
        led = SprintLedger()
        led.spend(49.0, "judges")
        with self.assertRaises(BudgetExceeded):
            led.spend(1.01, "more")
        self.assertEqual(led.spent, 49.0)

    def test_parallel_runs_and_records_errors(self):
        jobs = {f"j{i}": (lambda i=i: i * 2) for i in range(50)}
        jobs["bad"] = lambda: 1 / 0
        out = run_parallel(jobs)
        self.assertEqual(len(out["results"]), 50)
        self.assertIn("bad", out["errors"])
        self.assertTrue(out["within_15min"])

    def test_baseline_degree_31(self):
        self.assertEqual(recompute_degree({})["degree"], 31)

    def test_proxy_cannot_raise_human_components(self):
        self.assertFalse(proxy_guard("human_gold", "proxy")[0])
        self.assertFalse(proxy_guard("real_chat", "third_party")[0])
        self.assertFalse(proxy_guard("calibration", "proxy")[0])
        self.assertTrue(proxy_guard("human_gold", "human_labeled")[0])
        self.assertTrue(proxy_guard("paraphrase", "proxy")[0])

    def test_degree_moves_only_with_scores(self):
        up = recompute_degree({"paraphrase": 55, "japanese": 49})
        self.assertGreaterEqual(up["degree"], 31)
        self.assertEqual(up["weakest"], "real_chat")

if __name__ == "__main__":
    unittest.main()

class ProofSprintIntegrityTest(unittest.TestCase):
    # docs/124: degenerate shapes measured 2026-12-14
    def test_respelled_component_cannot_evade_proxy_guard(self):
        for c in ("Human_Gold", " human_gold", "human-gold",
                  "REAL_CHAT", "Calibration"):
            self.assertFalse(proxy_guard(c, "proxy")[0], c)
        self.assertTrue(proxy_guard("human_gold", " Human_Labeled ")[0])
        self.assertFalse(proxy_guard("unknown_x", "proxy")[0])
        self.assertFalse(proxy_guard("paraphrase", "  ")[0])

    def test_ledger_invalid_measurement_refused(self):
        nan = float("nan")
        for cap, amt in [(nan, 1e9), (50, nan), (50, -1000), (50, True)]:
            with self.assertRaises(ValueError):
                SprintLedger(cap).spend(amt, "x")

    def test_degree_invalid_scores_refused(self):
        nan = float("nan")
        for s in ({"synthetic": True}, {"synthetic": "90"},
                  {"synthetic": nan},
                  {"paraphrase": 55, "PARAPHRASE": 60}):
            with self.assertRaises((ValueError, KeyError)):
                recompute_degree(s)
        self.assertEqual(recompute_degree({})["degree"], 31)
