import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import user_model_store as ums


class TestRegistry(unittest.TestCase):
    def test_750_base_categorized_unique(self):
        reg = ums.attribute_registry()
        self.assertEqual(len(reg), 750)
        self.assertEqual(len({r["name"] for r in reg}), 750)
        self.assertEqual(len({r["category"] for r in reg}), 25)

    def test_750_is_base_not_cap(self):
        s = ums.UserModelStore()
        self.assertEqual(s.seed_registry(), 750)
        for i in range(300):  # grow past 750 without limit
            s.propose_attribute(f"emergent_{i}", "emergent")
        counts = s.registry_counts()
        self.assertEqual(counts["total"], 1050)
        self.assertEqual(counts["proposed"], 300)
        self.assertEqual(counts["active"], 750)

    def test_lifecycle_propose_activate_deprecate_merge(self):
        s = ums.UserModelStore(); s.seed_registry()
        self.assertTrue(s.propose_attribute("new_attr", "emergent")["created"])
        self.assertFalse(s.propose_attribute("new_attr", "emergent")["created"])
        s.activate_attribute("new_attr")
        s.merge_attribute("new_attr", "price_00")
        self.assertEqual(s.resolve_attribute("new_attr"), "price_00")
        s.deprecate_attribute("price_01")
        self.assertEqual(s.registry_counts()["deprecated"], 1)
        with self.assertRaises(ValueError):
            s.propose_attribute("religion", "emergent")
        with self.assertRaises(ValueError):
            s.merge_attribute("price_02", "no_such_attr")

    def test_evolution_generates_candidates(self):
        s = ums.UserModelStore(); s.seed_registry()
        rows = [{"user": f"u{i}", "attribute": "unregistered_signal",
                 "value": "v", "confidence": 0.9} for i in range(5)]
        s.ingest_batch(rows)
        s.add_traces_batch([{"user": f"u{i}", "whys": ["gift_deadline"],
                             "transaction": "t"} for i in range(5)])
        out = s.evolve_registry(min_support=3, auto_activate_support=3)
        names = {c["name"] for c in out["proposed"]}
        self.assertIn("unregistered_signal", names)
        self.assertIn("why_gift_deadline", names)
        self.assertGreaterEqual(out["registry"]["total"], 752)
        self.assertTrue(out["activated"])


class TestStore(unittest.TestCase):
    def test_persistence_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "m.db")
            s = ums.UserModelStore(path); s.seed_registry()
            s.observe("u1", "price_00", "6000-9000", confidence=0.92)
            s.close()
            s2 = ums.UserModelStore(path)
            st = s2.state("u1")
            self.assertEqual(st["stated"]["price_00"]["value"], "6000-9000")
            self.assertEqual(s2.counts()["registry"], 750)
            s2.close()

    def test_owner_wins_and_threshold_withholds(self):
        s = ums.UserModelStore()
        s.correct("u1", "price_band", "owner_value")
        s.observe("u1", "price_band", "system_value", confidence=0.99)
        s.observe("u1", "shoe_size", "27", confidence=0.3)
        st = s.state("u1")
        self.assertEqual(st["stated"]["price_band"]["value"], "owner_value")
        self.assertIn("shoe_size", st["below_threshold"])
        self.assertEqual(s.effective("u1", "unknown")["status"], "unmeasured")

    def test_batch_1000_users(self):
        s = ums.UserModelStore(); s.seed_registry()
        rows = ums.synthetic_rows(1000, 20, seed=7)
        self.assertEqual(s.ingest_batch(rows), 20000)
        c = s.counts()
        self.assertEqual((c["users"], c["observations"]), (1000, 20000))

    def test_associations_support_gated(self):
        s = ums.UserModelStore()
        rows = []
        for i in range(5):
            rows += [{"user": f"u{i}", "attribute": "a", "value": "x",
                      "confidence": 0.9},
                     {"user": f"u{i}", "attribute": "b", "value": "y",
                      "confidence": 0.9}]
        s.ingest_batch(rows)
        assoc = s.associations(min_support=3)
        self.assertEqual(len(assoc), 1)
        self.assertEqual(assoc[0]["support_users"], 5)
        self.assertEqual(assoc[0]["status"], "candidate")


class TestCalibration(unittest.TestCase):
    def test_known_bins_ece_brier(self):
        pairs = [(0.9, True)] * 9 + [(0.9, False)]
        cal = ums.calibrate(pairs)
        self.assertEqual(cal["n"], 10)
        top = cal["bins"][9]
        self.assertEqual((top["n"], top["accuracy"]), (10, 0.9))
        self.assertAlmostEqual(cal["ece"], 0.0, places=4)
        self.assertAlmostEqual(cal["brier"], 0.09, places=4)

    def test_empty_is_unmeasured_and_overconfidence_detected(self):
        self.assertEqual(ums.calibrate([])["status"], "unmeasured")
        well = ums.calibrate(ums.synthetic_calibration_pairs(10000, 42))
        over = ums.calibrate(ums.synthetic_calibration_pairs(
            10000, 42, overconfidence=0.15))
        self.assertLess(well["ece"], 0.02)
        self.assertGreater(over["ece"], 0.1)


class TestStoreIntegrity(unittest.TestCase):
    """docs/164: store follows parent contracts, not looser copies."""

    def test_owner_source_respelling_keeps_protection(self):
        s = ums.UserModelStore(); s.seed_registry()
        s.observe("u1", "price_00", "sys", confidence=0.9, source="system")
        s.observe("u1", "price_00", "owner_fix", confidence=1.0,
                  source="Owner")
        s.observe("u1", "price_00", "sys2", confidence=0.99,
                  source="system")
        stated = s.state("u1")["stated"]["price_00"]
        self.assertEqual(stated["value"], "owner_fix")
        self.assertEqual(stated["source"], "owner")

    def test_source_and_note_must_be_strings(self):
        s = ums.UserModelStore()
        for kw in ({"source": 123}, {"source": None}, {"source": True},
                   {"source": ""}, {"note": 123}, {"note": None}):
            with self.assertRaises(ValueError):
                s.observe("u1", "a", "v", confidence=0.9, **kw)
        s.observe("u1", "a", "v", confidence=0.9, note="")  # default ok

    def test_now_must_be_finite(self):
        s = ums.UserModelStore()
        s.observe("u1", "a", "v", confidence=0.9)
        for bad in (float("nan"), float("inf"), float("-inf"), True, "x"):
            with self.assertRaises(ValueError):
                s.state("u1", now=bad)
            with self.assertRaises(ValueError):
                s.effective("u1", "a", now=bad)
            with self.assertRaises(ValueError):
                s.associations(now=bad)

    def test_support_counts_validated(self):
        s = ums.UserModelStore(); s.seed_registry()
        for bad in (True, -5, 2.9, "99", None):
            with self.assertRaises(ValueError):
                s.propose_attribute("x_attr", "emergent", support=bad)
        with self.assertRaises(ValueError):
            s.propose_attribute("x_attr", "emergent", rationale=None)
        with self.assertRaises(ValueError):
            s.propose_attribute("x_attr", "emergent", rationale=123)
        self.assertTrue(s.propose_attribute(
            "x_attr", "emergent", rationale="", support=0)["created"])
        for bad in (-1, "no", float("nan"), True):
            with self.assertRaises(ValueError):
                s.evolve_registry(auto_activate_support=bad)
        for bad in (0, True, "3"):
            with self.assertRaises(ValueError):
                s.generate_candidates(min_support=bad)

    def test_associations_window_and_limit_validated(self):
        s = ums.UserModelStore()
        with self.assertRaises(ValueError):
            s.associations(window="bogus")
        for bad in (-1, 0, True, "1"):
            with self.assertRaises(ValueError):
                s.associations(limit=bad)
        self.assertEqual(s.associations(limit=1), [])

    def test_whys_bare_string_refused_tuple_ok(self):
        s = ums.UserModelStore()
        with self.assertRaises(ValueError):
            s.add_traces_batch([{"user": "u1", "whys": "abc",
                                 "transaction": "t"}])
        self.assertEqual(s.add_traces_batch(
            [{"user": "u1", "whys": ("gift",), "transaction": "t"}]), 1)

    def test_self_merge_and_link_cycle_refused_canonically(self):
        s = ums.UserModelStore(); s.seed_registry()
        with self.assertRaises(ValueError):
            s.merge_attribute("price_03", "Price-03")
        with self.assertRaises(ValueError):
            s.link_identity("U9", "u9")
        s.link_identity("alice", "bob")       # bob -> alice
        with self.assertRaises(ValueError):
            s.link_identity("bob", "alice")   # would close a cycle
        s.link_identity("alice", "bob")       # idempotent relink ok

    def test_ingest_batch_shape(self):
        s = ums.UserModelStore()
        row = {"user": "u1", "attribute": "a", "value": "v",
               "confidence": 0.9}
        for bad in ("abc", b"abc", row, [row, "nope"], 123):
            with self.assertRaises(ValueError):
                s.ingest_batch(bad)
        self.assertEqual(s.ingest_batch((row,)), 1)          # tuple ok
        self.assertEqual(s.ingest_batch(iter([row])), 1)     # generator ok

    def test_why_patterns_floor_is_recurrence(self):
        s = ums.UserModelStore()
        s.add_traces_batch([
            {"user": "u1", "whys": ["speed", "cost"], "transaction": "t1"},
            {"user": "u1", "whys": ["speed"], "transaction": "t2"}])
        self.assertEqual(s.why_patterns("u1"),
                         [{"why": "speed", "support": 2}])
        for bad in (0, 1, -1, True, 1.5, 2.0, float("nan"), "2", None):
            with self.assertRaises(ValueError):
                s.why_patterns("u1", min_support=bad)

    def test_generate_limit_validated(self):
        s = ums.UserModelStore(); s.seed_registry()
        s.ingest_batch([{"user": f"u{i}", "attribute": "new_signal",
                         "value": "v", "confidence": 0.9}
                        for i in range(5)])
        for bad in (0, -1, True, 1.5, float("nan"), "5", None):
            with self.assertRaises(ValueError):
                s.generate_candidates(limit=bad)
        self.assertEqual(len(s.generate_candidates(limit=1)), 1)

    def test_calibrate_bins_bounded_and_pairs_shape(self):
        self.assertEqual(ums.calibrate([(0.9, True)], bins=1000)["n"], 1)
        for bad_bins in (0, -1, 1001, 10 ** 6, True, 2.0, "10"):
            with self.assertRaises(ValueError):
                ums.calibrate([(0.9, True)], bins=bad_bins)
        for bad_pairs in (123, None, "ab", [None], [(0.9,)],
                          [(0.9, True, 1)]):
            with self.assertRaises(ValueError):
                ums.calibrate(bad_pairs)
        self.assertEqual(ums.calibrate(iter([(0.9, True)]))["n"], 1)


if __name__ == "__main__":
    unittest.main()
