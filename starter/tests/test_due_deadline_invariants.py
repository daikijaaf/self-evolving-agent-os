"""Date-only due semantics + invariant gate (2026-12-12 evolution).

Regression: date-only due read as start-of-day marked items
overdue (weight 0.95) on the morning of their due date.
"""
import unittest
from datetime import datetime

from chief.core import Register, auto_label, due_deadline
from chief.invariants import check_invariants


class DueDeadlineTest(unittest.TestCase):
    def test_date_only_is_inclusive_day(self):
        self.assertEqual(due_deadline("2026-12-12"),
                         datetime(2026, 12, 13))

    def test_datetime_keeps_exact_instant(self):
        self.assertEqual(due_deadline("2026-12-12T09:00:00"),
                         datetime(2026, 12, 12, 9))

    def test_none_and_garbage(self):
        self.assertIsNone(due_deadline(None))
        self.assertIsNone(due_deadline("soon"))

    def test_auto_label_not_overdue_on_due_date_morning(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "due today", owner="o",
                                  due="2026-12-12")
        added = auto_label(reg, now=datetime(2026, 12, 12, 0, 30))
        weights = {a["label"]: a["weight"] for a in added
                   if a["item_id"] == item_id}
        self.assertEqual(weights.get("overdue-risk"), 0.7)  # due-soon

    def test_auto_label_overdue_day_after(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "due yesterday", owner="o",
                                  due="2026-12-12")
        added = auto_label(reg, now=datetime(2026, 12, 13, 0, 30))
        weights = {a["label"]: a["weight"] for a in added
                   if a["item_id"] == item_id}
        self.assertEqual(weights.get("overdue-risk"), 0.95)


class InvariantsTest(unittest.TestCase):
    def test_clean_register_ok_and_missing_reported(self):
        reg = Register(":memory:")
        reg.add_item("action", "no due here", owner="o")
        report = check_invariants(reg)
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["missing"]["open_missing_due"], 1)

    def test_false_overdue_detected(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o",
                                  due="2026-12-12")
        reg.add_label(item_id, "overdue-risk", weight=0.95,
                      source="auto", now=datetime(2026, 12, 12, 1))
        report = check_invariants(reg, now=datetime(2026, 12, 12, 12))
        self.assertFalse(report["ok"])
        self.assertEqual(
            report["violations"]["false_overdue_on_due_date"], 1)
        self.assertEqual(
            report["missing"]["false_overdue_historical_total"], 1)

    def test_false_overdue_ages_out_of_violation_not_history(self):
        # Append-only rows are never deleted; a fixed bug must still
        # let the gate go green, with the total kept as state.
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o",
                                  due="2026-12-12")
        reg.add_label(item_id, "overdue-risk", weight=0.95,
                      source="auto", now=datetime(2026, 12, 12, 1))
        report = check_invariants(reg, now=datetime(2026, 12, 20, 12),
                                  schedule={"jobs": []})
        self.assertEqual(
            report["violations"]["false_overdue_on_due_date"], 0)
        self.assertEqual(
            report["missing"]["false_overdue_historical_total"], 1)
        self.assertTrue(report["ok"], report)


class DuplicateLabelTest(unittest.TestCase):
    def _seq(self, reg, item_id, weights):
        for i, w in enumerate(weights):
            reg.add_label(item_id, "overdue-risk", weight=w,
                          source="auto",
                          now=datetime(2026, 12, 11, 17 + i))

    def test_consecutive_repeat_is_duplicate(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o")
        self._seq(reg, item_id, [0.7, 0.7])
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12))
        self.assertEqual(
            r["violations"]["duplicate_label_assertions_7d"], 1)

    def test_weight_return_is_not_duplicate(self):
        # 0.7 -> 0.95 -> 0.7: state changed and changed back.
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o")
        self._seq(reg, item_id, [0.7, 0.95, 0.7])
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12))
        self.assertEqual(
            r["violations"]["duplicate_label_assertions_7d"], 0)

    def test_flood_counts_adjacent_not_combinatorial(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o")
        self._seq(reg, item_id, [0.7, 0.7, 0.7])
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12))
        self.assertEqual(
            r["violations"]["duplicate_label_assertions_7d"], 2)


class FreshnessInvariantsTest(unittest.TestCase):
    SCHED = {"jobs": [{"name": "hourly-triage", "cadence_hours": 1},
                      {"name": "weekly-x", "cadence_hours": 168}]}

    def _job(self, reg, name, ran_at, status="ok"):
        reg.conn.execute(
            "INSERT INTO job_runs(job,ran_at,status,detail) "
            "VALUES(?,?,?,'')", (name, ran_at, status))
        reg.conn.commit()

    def test_never_run_is_missing_not_violation(self):
        reg = Register(":memory:")
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12),
                             schedule=self.SCHED)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["missing"]["expected_jobs_never_run_ok"], 2)
        self.assertIsNone(r["freshness"]["job_age_hours"]["weekly-x"])

    def test_stale_job_and_stale_predictions_are_violations(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o")
        self._job(reg, "hourly-triage", "2026-12-12T08:00:00")
        reg.conn.execute(
            "INSERT INTO predictions(item_id,predicted_at,score) "
            "VALUES(?,'2026-12-12T07:00:00',0.5)", (item_id,))
        reg.conn.commit()
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12),
                             schedule=self.SCHED)
        self.assertFalse(r["ok"])
        self.assertEqual(r["violations"]["stale_expected_jobs"], 1)
        self.assertEqual(
            r["violations"]["predictions_stale_vs_last_triage"], 1)
        self.assertEqual(r["missing"]["open_without_fresh_prediction"], 1)

    def test_same_cycle_prediction_passes(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "x", owner="o")
        self._job(reg, "hourly-triage", "2026-12-12T11:30:00")
        reg.conn.execute(
            "INSERT INTO predictions(item_id,predicted_at,score) "
            "VALUES(?,'2026-12-12T11:30:00',0.5)", (item_id,))
        reg.conn.commit()
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12),
                             schedule=self.SCHED)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["missing"]["open_without_fresh_prediction"], 0)

    def test_stale_job_named_with_structural_flag(self):
        # Runner every 1h, cadence 0.25h: threshold 0.5h, median
        # interval 1.0h > threshold, so staleness is structural.
        reg = Register(":memory:")
        for t in ("2026-12-12T09:00:00", "2026-12-12T10:00:00",
                  "2026-12-12T11:00:00"):
            self._job(reg, "chat-check", t)
        sched = {"jobs": [{"name": "chat-check",
                           "cadence_hours": 0.25}]}
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12),
                             schedule=sched)
        self.assertEqual(r["violations"]["stale_expected_jobs"], 1)
        d = r["freshness"]["stale_jobs"][0]
        self.assertEqual(d["name"], "chat-check")
        self.assertEqual(d["age_hours"], 1.0)
        self.assertEqual(d["threshold_hours"], 0.5)
        self.assertEqual(d["median_interval_hours"], 1.0)
        self.assertTrue(d["structural"])

    def test_stopped_job_is_not_structural(self):
        # Runner matched cadence, then stopped: stale, not structural.
        reg = Register(":memory:")
        for t in ("2026-12-12T08:00:00", "2026-12-12T08:15:00",
                  "2026-12-12T08:30:00"):
            self._job(reg, "chat-check", t)
        sched = {"jobs": [{"name": "chat-check",
                           "cadence_hours": 0.25}]}
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12),
                             schedule=sched)
        d = r["freshness"]["stale_jobs"][0]
        self.assertEqual(d["median_interval_hours"], 0.25)
        self.assertFalse(d["structural"])


class CompletenessTest(unittest.TestCase):
    def test_rates_and_overlap(self):
        reg = Register(":memory:")
        reg.add_item("action", "full", owner="o", due="2026-12-20",
                     source_ts="2026-12-12T09:00:00",
                     definition_of_done="shipped")
        reg.add_item("action", "bare", owner="o")
        reg.add_item("action", "due only", owner="o",
                     due="2026-12-20")
        c = check_invariants(reg)["completeness"]
        self.assertEqual(c["open_total"], 3)
        self.assertEqual(c["missing_due_rate"], round(1 / 3, 4))
        self.assertEqual(c["missing_any"], 2)
        self.assertEqual(c["missing_all"], 1)
        self.assertEqual(c["fully_specified"], 1)
        self.assertEqual(c["fully_specified_rate"], round(1 / 3, 4))

    def test_no_open_items_rate_is_none_not_zero(self):
        reg = Register(":memory:")
        c = check_invariants(reg)["completeness"]
        self.assertEqual(c["open_total"], 0)
        self.assertIsNone(c["missing_any_rate"])
        self.assertIsNone(c["fully_specified_rate"])

class PredictionCoverageTest(unittest.TestCase):
    def _setup(self, n_items, pred_item_indexes, runs):
        reg = Register(":memory:")
        ids = [reg.add_item("action", f"i{k}", owner="o")[0]
               for k in range(n_items)]
        for t in runs:
            reg.conn.execute(
                "INSERT INTO job_runs(job,ran_at,status,detail) "
                "VALUES('hourly-triage',?,'ok','')", (t,))
        for k in pred_item_indexes:
            reg.conn.execute(
                "INSERT INTO predictions(item_id,predicted_at,score) "
                "VALUES(?,'2026-12-12T11:30:00',0.5)", (ids[k],))
        reg.conn.commit()
        return check_invariants(
            reg, now=datetime(2026, 12, 12, 12),
            schedule={"jobs": []}, prediction_cap=2
        )["prediction_coverage"]

    def test_at_ceiling_excess_zero(self):
        # 5 open, 1 run, cap 2: without=3 is the floor, not failure.
        c = self._setup(5, [0, 1], ["2026-12-12T11:30:00"])
        self.assertEqual(c["with_fresh"], 2)
        self.assertEqual(c["without_fresh"], 3)
        self.assertEqual(c["floor_without_fresh"], 3)
        self.assertEqual(c["excess_without_fresh"], 0)
        self.assertEqual(c["fresh_rate"], 0.4)

    def test_overlap_runs_excess_positive(self):
        # 2 runs could cover 4 distinct; same 2 covered: excess 2.
        c = self._setup(5, [0, 1], ["2026-12-12T10:30:00",
                                     "2026-12-12T11:30:00"])
        self.assertEqual(c["max_coverable"], 4)
        self.assertEqual(c["excess_without_fresh"], 2)

    def test_beyond_cap_excess_negative_and_empty_rate_none(self):
        # Non-triage callers covered 3 with no triage run: excess -3.
        c = self._setup(3, [0, 1, 2], [])
        self.assertEqual(c["excess_without_fresh"], -3)
        empty = self._setup(0, [], [])
        self.assertIsNone(empty["fresh_rate"])
        self.assertEqual(empty["excess_without_fresh"], 0)


class UnknownStatusTest(unittest.TestCase):
    def test_unknown_status_is_violation_not_open(self):
        reg = Register(":memory:")
        reg.add_item("action", "normal", owner="o")
        bad = reg.add_item("action", "migrated", owner="o")[0]
        # Bypass write-path validation, as a migration/restore would.
        reg.conn.execute(
            "UPDATE items SET status='archived' WHERE id=?", (bad,))
        reg.conn.commit()
        r = check_invariants(reg, schedule={"jobs": []})
        self.assertEqual(r["violations"]["unknown_status_items"], 1)
        self.assertFalse(r["ok"])
        # One open definition: unknown counts as open nowhere.
        self.assertEqual(r["completeness"]["open_total"], 1)
        self.assertEqual(r["prediction_coverage"]["open_total"], 1)
        self.assertEqual(r["missing"]["open_missing_due"], 1)

    def test_known_statuses_no_violation(self):
        reg = Register(":memory:")
        reg.add_item("action", "a", owner="o")
        done = reg.add_item("action", "b", owner="o")[0]
        reg.update_item(done, status="done")
        r = check_invariants(reg, schedule={"jobs": []})
        self.assertEqual(r["violations"]["unknown_status_items"], 0)
        self.assertEqual(r["completeness"]["open_total"], 1)


class OrphanEventTest(unittest.TestCase):
    def _event_item_ids(self, reg):
        return [r[0] for r in reg.conn.execute(
            "SELECT item_id FROM events ORDER BY id")]

    def test_audit_parse_explicit_references_only(self):
        reg = Register(":memory:")
        item_id, _ = reg.add_item("action", "real", owner="o")
        # Thought id first, real item reference later: link the item.
        reg.audit("thought-add",
                  f"thought #999 [premise] via test item #{item_id}")
        # Thought id alone and a kind-word count: no link invented.
        reg.audit("thought-add", "thought #998 [premise] via test")
        reg.audit("job", "hourly-triage: ok risk 5 items scanned")
        # Decision format keeps its leading #id link.
        reg.audit("decision", f"#{item_id}: chosen")
        ids = self._event_item_ids(reg)
        # First two events are add_item's audits, both item-linked.
        self.assertEqual(ids, [item_id, item_id, item_id,
                               None, None, item_id])

    def test_orphan_event_recent_violation_old_historical(self):
        reg = Register(":memory:")
        reg.add_item("action", "real", owner="o")
        # Bypass the parse fix, as pre-fix history / direct SQL would.
        reg.conn.execute(
            "INSERT INTO events(ts,event_type,item_id,detail,meta) "
            "VALUES('2026-12-12T10:00:00','thought-add',999,'x','{}')")
        reg.conn.execute(
            "INSERT INTO events(ts,event_type,item_id,detail,meta) "
            "VALUES('2026-11-01T10:00:00','thought-add',998,'x','{}')")
        reg.conn.commit()
        r = check_invariants(reg, now=datetime(2026, 12, 12, 12),
                             schedule={"jobs": []})
        self.assertEqual(r["violations"]["orphan_events"], 1)
        self.assertEqual(
            r["missing"]["orphan_events_historical_total"], 2)
        self.assertFalse(r["ok"])
        # After the window, history remains but no longer blocks ok
        # on this check (other violations may still apply).
        r2 = check_invariants(reg, now=datetime(2026, 12, 25, 12),
                              schedule={"jobs": []})
        self.assertEqual(r2["violations"]["orphan_events"], 0)
        self.assertEqual(
            r2["missing"]["orphan_events_historical_total"], 2)


if __name__ == "__main__":
    unittest.main()
