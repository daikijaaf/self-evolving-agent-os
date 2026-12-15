import random
import unittest

from modules.neural_real import Calibrator, apply_to_user_model
from modules.user_model import UserModel


class TestCalibrator(unittest.TestCase):
    def test_uncalibrated_passthrough(self):
        self.assertEqual(Calibrator().calibrate(0.92), (0.92, False))

    def test_isotonic_monotone_and_corrects_overconfidence(self):
        rng = random.Random(1)
        scores, outcomes = [], []
        for _ in range(2000):
            true_p = rng.random()
            scores.append(min(0.99, true_p + 0.25))  # overconfident
            outcomes.append(1 if rng.random() < true_p else 0)
        cal = Calibrator().fit(scores, outcomes)
        rates = [r for _, _, r, _ in cal.table]
        self.assertEqual(rates, sorted(rates))
        value, was = cal.calibrate(0.95)
        self.assertTrue(was)
        self.assertLess(value, 0.95)

    def test_gap_is_uncalibrated_not_nearest(self):
        # docs/147: data only at 0.05/0.95 previously mapped 0.5 to
        # the nearest block's 0.0 flagged calibrated.
        cal = Calibrator().fit([0.05, 0.95], [0, 1])
        self.assertEqual(cal.calibrate(0.5), (0.5, False))
        self.assertEqual(cal.calibrate(0.05), (0.0, True))
        self.assertEqual(cal.calibrate(0.95), (1.0, True))

    def test_degenerate_bins_and_bool_outcomes(self):
        for bins in (0, -1, True, 2.5, float("nan")):
            with self.assertRaises(ValueError):
                Calibrator(bins=bins)
        with self.assertRaises(ValueError):
            Calibrator().fit([0.9, 0.1], [True, False])
        cal = Calibrator()
        cal.bins = 0  # post-construction mutation
        with self.assertRaises(ValueError):
            cal.fit([0.5], [1])

    def test_failed_refit_clears_table(self):
        cal = Calibrator().fit([0.9] * 10, [1] * 10)
        self.assertTrue(cal.calibrate(0.9)[1])
        with self.assertRaises(ValueError):
            cal.fit([1.5], [1])
        self.assertEqual(cal.calibrate(0.9), (0.9, False))
        self.assertEqual(cal.n, 0)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            Calibrator().fit([1.5], [1])
        with self.assertRaises(ValueError):
            Calibrator().fit([0.5], [2])
        with self.assertRaises(ValueError):
            Calibrator().calibrate(float("nan"))


class TestUserModelHook(unittest.TestCase):
    def test_hook_calibrates_confidence(self):
        cal = Calibrator().fit([0.9] * 100, [1] * 60 + [0] * 40)
        model = apply_to_user_model(UserModel(), cal)
        model.observe("u1", "price_band", "6000-9000", confidence=0.92)
        state = model.state("u1")
        self.assertAlmostEqual(state["stated"]["price_band"]["confidence"], 0.6, places=3)


if __name__ == "__main__":
    unittest.main()
