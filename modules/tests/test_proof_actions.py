import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proof_actions import (  # noqa: E402
    FrozenSuite, brier, calibration_error, field_trace, log_loss,
    prediction_eligibility, proof_degree, suite_hash, wilson)


class ProofActionsTest(unittest.TestCase):
    def test_brier_and_log_loss(self):
        assert brier([(1.0, 1), (0.0, 0)]) == 0.0
        assert abs(brier([(0.5, 1), (0.5, 0)]) - 0.25) < 1e-9
        assert log_loss([(0.9, 1)]) < log_loss([(0.1, 1)])
        assert brier([]) is None


    def test_calibration_refuses_small_n(self):
        assert calibration_error([(0.5, 1)] * 29) is None
        assert calibration_error([(0.5, 1), (0.5, 0)] * 20) == 0.0


    def test_wilson_interval(self):
        lo, hi = wilson(10, 20)
        assert lo < 0.5 < hi
        assert wilson(0, 0) == (None, None)


    def test_eligibility_refuses_circular_and_missing_due(self):
        pred = {"basis": '{"overdue": 0.4}'}
        ok, reasons = prediction_eligibility(
            pred, {"due": None, "status": "open"}, True)
        assert not ok
        assert "circular_basis_overdue" in reasons
        assert "due_missing" in reasons
        ok, reasons = prediction_eligibility(
            {"basis": '{"label:x": 0.1}'},
            {"due": "2026-12-01", "status": "done"}, True)
        assert ok and reasons == []


    def test_frozen_suite_scores_once(self):
        suite = FrozenSuite("t", [("a", "x"), ("b", "y")])
        assert suite.hash == suite_hash([("b", "y"), ("a", "x")])
        out = suite.score(lambda t: "x")
        assert out["correct"] == 1 and out["n"] == 2
        try:
            suite.score(lambda t: "x")
            assert False, "second scoring must raise"
        except RuntimeError:
            pass


    def test_field_trace_unmeasured_not_zero(self):
        trace = field_trace([1, 2, 9], 0, 0, 3, 4, 2)
        assert trace["lateral_yield"] is None
        assert trace["dimension_coverage"] == "3/20"
        assert trace["gate_pass_rate"] == 0.75
        assert field_trace([], 4, 1, 0, 0, 0)["empty_spin"] is True


    def test_proof_degree_weakest_link(self):
        out = proof_degree({"a": (90, 0.5), "b": (10, 0.5)})
        assert out["degree"] == 50
        assert out["weakest"] == "b" and out["claim_cap"] == 10


class ProofActionsIntegrityTest(unittest.TestCase):
    """v1.135 docs/132: degenerate shapes never read as scores."""

    def assertRaisesValue(self, fn):
        with self.assertRaises(ValueError):
            fn()

    def test_calibration_degenerate_not_perfect(self):
        nan = float("nan")
        for pairs, kw in [([(nan, 1)] * 40, {}),
                          ([(2, 1)] * 40, {}),
                          ([(0.5, 2)] * 40, {}),
                          ([(0.5, 1)] * 40, {"bins": 0}),
                          ([(0.5, 1)] * 40, {"bins": -1}),
                          ([(True, 1)] * 40, {})]:
            self.assertRaisesValue(
                lambda p=pairs, k=kw: calibration_error(p, **k))
        assert calibration_error([(0.5, 1), (0.5, 0)] * 20) == 0.0

    def test_brier_log_loss_wilson_degenerate(self):
        nan = float("nan")
        self.assertRaisesValue(lambda: brier([(nan, 1)]))
        self.assertRaisesValue(lambda: brier([(0.5, "no")]))
        self.assertRaisesValue(lambda: log_loss([(0.0, 1)], eps=2))
        self.assertRaisesValue(lambda: log_loss([(0.5, 1)], eps=nan))
        self.assertRaisesValue(lambda: wilson(nan, 20))
        self.assertRaisesValue(lambda: wilson(5, -20))
        self.assertRaisesValue(lambda: wilson(30, 20))
        self.assertRaisesValue(lambda: wilson(10, 20, z=nan))
        lo, hi = wilson(10, 20)
        assert lo < 0.5 < hi

    def test_eligibility_safest_verdict(self):
        item = {"due": "2026-12-01", "status": "done"}
        ok, reasons = prediction_eligibility({"basis": "x"}, item, "no")
        assert not ok and "horizon_not_passed" in reasons
        for basis in ("Overdue risk", "over\u200bdue", ["overdue"]):
            ok, reasons = prediction_eligibility(
                {"basis": basis}, item, True)
            assert not ok and "circular_basis_overdue" in reasons
        ok, reasons = prediction_eligibility(
            {"basis": "x"}, {"due": "  ", "status": "done"}, True)
        assert not ok and "due_missing" in reasons
        ok, reasons = prediction_eligibility({"basis": "x"}, item, True)
        assert ok and reasons == []

    def test_suite_duplicate_and_mutation_refused(self):
        self.assertRaisesValue(
            lambda: FrozenSuite("t", [("a", "x"), ("a", "x")]))
        suite = FrozenSuite("t", [("a", "x")])
        suite.cases.append(("b", "y"))
        with self.assertRaises(RuntimeError):
            suite.score(lambda t: "x")

    def test_field_trace_and_degree_degenerate(self):
        self.assertRaisesValue(lambda: field_trace([1], 2, 5, 3, 4, 2))
        self.assertRaisesValue(lambda: field_trace([1], 2, 1, 9, 4, 2))
        self.assertRaisesValue(lambda: field_trace([1], -2, -1, -3, 4, -2))
        self.assertRaisesValue(lambda: field_trace("abc", 2, 1, 3, 4, 2))
        self.assertRaisesValue(
            lambda: field_trace([0, 21], 2, 1, 3, 4, 2))
        self.assertRaisesValue(lambda: proof_degree({"a": (500, 1)}))
        self.assertRaisesValue(
            lambda: proof_degree({"a": (90, -1), "b": (10, 2)}))
        self.assertRaisesValue(lambda: proof_degree({}))
        self.assertRaisesValue(
            lambda: proof_degree({"a": (float("nan"), 1)}))
        out = proof_degree({"a": (90, 0.5), "b": (10, 0.5)})
        assert out["degree"] == 50 and out["claim_cap"] == 10
