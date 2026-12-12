"""Invariant gate (supervisor correction #13, 2026-12-12).

Rules existed in a ledger file while violations recurred, because
nothing mechanical checked them. This module is that check: pure
read-only queries over the register, each returning a count that
must be zero (violations) or a measured quantity (missing fields,
reported, never silently zero). A cycle may not report "ok" while
any violation count is non-zero; missing-field counts are state,
not health, and are reported as unmeasured.

Checks:
- duplicate label assertions: same (item, label, source, weight)
  re-asserted within 7 days with no intervening assertion for that
  (item, label, source) (append-only ledger: a weight that changed
  and changed back, e.g. 0.7 -> 0.95 -> 0.7, is a state return, not
  a duplicate; counting all same-weight pairs also inflated
  combinatorially, n repeats counting n(n-1)/2);
- empty normalized titles (merge-collision risk);
- orphan labels (item_id with no item);
- orphan events (item_id with no item): the event ledger's item_id
  was regex-parsed from free-text audit detail, and a bare "#N"
  matched thought ids while kind words matched counts, so live
  2026-12-12 252 of 502 non-null event item_ids pointed at no item
  (239 thought-add, 13 job) while orphan_labels read 0. The parse
  now accepts only explicit item references; the violation counts
  orphan events inside orphan_event_window_days (default 7, as
  false_overdue) and the all-time total is
  missing.orphan_events_historical_total, because append-only
  history as a permanent violation cannot distinguish a new
  regression from the fixed one. Predictions are not gated here:
  they are written with a validated item_id, not parsed text
  (live orphan predictions 0); if that write path changes, gate
  it then.
- false overdue: auto overdue-risk at weight >= 0.95 asserted on
  or before a date-only due date (due date is inclusive; see
  core.due_deadline). The violation counts only assertions inside
  false_overdue_window_days (default 7, the duplicate-assertion
  relevance window); the all-time total is reported as
  missing.false_overdue_historical_total. Counting history as a
  violation forever made ok unreachable under append-only (rows
  are evidence, never deleted), so a permanently red gate could
  not distinguish a new regression from a fixed one. The window
  length is a convention, not measured; it is a parameter so a
  different relevance horizon needs no code change.
- stale expected jobs: a scheduled job whose last ok run is older
  than twice its cadence (the watchdog convention). A job that has
  never run ok is missing/unmeasured, not a violation: a fresh
  install has not broken anything yet. Each stale job is named in
  freshness.stale_jobs with age, cadence, threshold, the median
  interval between its ok runs, and structural=true when that median
  interval alone exceeds the threshold: the observed runner cadence
  then guarantees staleness in the tail of every cycle, which is a
  schedule/runner mismatch to fix, not a job that stopped. The count
  stays a violation either way; relaxing the cadence to green the
  gate would hide the mismatch.
- completeness: missing-field counts carry no denominator and no
  overlap, so "67 missing due" cannot distinguish 67/70 from
  67/700, nor scattered gaps from zero fully specified items.
  completeness reports open_total, per-field missing rate, and
  missing_any / missing_all / fully_specified counts with rates.
  Rates are None when there are no open items: unidentifiable is
  not zero. Counts only, never titles, so the block is safe to
  publish as an anonymized aggregate.
- prediction coverage: open_without_fresh_prediction is a bare
  count, but predict_all caps each triage run at prediction_cap
  (default 20) items, so with R ok triage runs inside the fresh
  window at most min(open, cap*R) open items can hold a fresh
  prediction from triage. prediction_coverage reports with_fresh,
  fresh_rate (None at open_total=0), triage_runs_in_window,
  max_coverable, floor_without_fresh = open - max_coverable, and
  excess_without_fresh = without - floor: 0 means coverage is at
  the design ceiling and the bare count is structural, positive
  means runs covered fewer distinct open items than they could
  (overlap or short runs), negative means non-triage prediction
  callers covered beyond the triage cap. Live 2026-12-12: open 82,
  1 run in window, with_fresh 20, without 62 = floor, excess 0;
  the bare 62 read as failure while being the ceiling.
- predictions stale vs last triage: hourly-triage logs predictions
  in the same cycle it runs, so a newest prediction older than the
  last ok triage run (beyond a 60s tolerance) means the cycle
  claimed ok without producing its predictions. Open items without
  a fresh prediction are missing, not violations: predict_all caps
  at the top 20 by risk, so full coverage was never the design.
- one open definition: completeness/missing counted open as
  NOT IN ('done','closed') while coverage counted OPEN_STATUSES.
  The two agree only while STATUSES is exactly those six; a future
  terminal status would count as open in one block and not the
  other, and an unknown status (migration, direct SQL, restore)
  counted as open in completeness yet invisible to coverage.
  Write-path validation does not cover those routes. All blocks
  now count OPEN_STATUSES, and status NOT IN STATUSES is the
  unknown_status_items violation, so drift is mechanical, not
  silent. Live 2026-12-12 aggregates: open 82, done 1, unknown 0;
  counts unchanged by the unification.
"""
from __future__ import annotations

import statistics
from datetime import timedelta

from .core import (DEFAULT_SCHEDULE, OPEN_STATUSES, STATUSES,
                   parse_dt, utcnow)


def check_invariants(register, now=None, schedule=None,
                     prediction_fresh_hours=2.0,
                     false_overdue_window_days=7, prediction_cap=20,
                     orphan_event_window_days=7):
    now = now or utcnow()
    schedule = schedule if schedule is not None else DEFAULT_SCHEDULE
    conn = register.conn
    one = lambda sql: conn.execute(sql).fetchone()[0]
    open_ph = ",".join("?" * len(OPEN_STATUSES))
    open_count = lambda where="": conn.execute(
        "SELECT COUNT(*) FROM items WHERE status IN (%s) %s"
        % (open_ph, where), OPEN_STATUSES).fetchone()[0]
    false_overdue_sql = (
        "SELECT COUNT(*) FROM labels l JOIN items i "
        "ON i.id=l.item_id WHERE l.label='overdue-risk' "
        "AND l.source='auto' AND l.weight>=0.95 "
        "AND length(i.due)=10 "
        "AND date(l.created_at)<=date(i.due)")
    false_overdue_cutoff = (
        now - timedelta(days=false_overdue_window_days)
    ).strftime("%Y-%m-%dT%H:%M:%S")
    orphan_event_sql = (
        "SELECT COUNT(*) FROM events e LEFT JOIN items i "
        "ON i.id=e.item_id WHERE e.item_id IS NOT NULL "
        "AND i.id IS NULL")
    orphan_event_cutoff = (
        now - timedelta(days=orphan_event_window_days)
    ).strftime("%Y-%m-%dT%H:%M:%S")
    violations = {
        "duplicate_label_assertions_7d": one(
            "SELECT COUNT(*) FROM labels a JOIN labels b "
            "ON a.item_id=b.item_id AND a.label=b.label "
            "AND a.source=b.source AND a.weight=b.weight "
            "AND a.id<b.id AND a.invalidates=0 AND b.invalidates=0 "
            "AND julianday(b.created_at)-julianday(a.created_at) "
            "BETWEEN 0 AND 7 "
            "AND NOT EXISTS (SELECT 1 FROM labels c "
            "WHERE c.item_id=a.item_id AND c.label=a.label "
            "AND c.source=a.source AND a.id<c.id AND c.id<b.id)"),
        "unknown_status_items": conn.execute(
            "SELECT COUNT(*) FROM items WHERE status NOT IN (%s)"
            % ",".join("?" * len(STATUSES)),
            STATUSES).fetchone()[0],
        "empty_normalized": one(
            "SELECT COUNT(*) FROM items WHERE normalized=''"),
        "orphan_labels": one(
            "SELECT COUNT(*) FROM labels l LEFT JOIN items i "
            "ON i.id=l.item_id WHERE i.id IS NULL"),
        "false_overdue_on_due_date": conn.execute(
            false_overdue_sql + " AND l.created_at>=?",
            (false_overdue_cutoff,)).fetchone()[0],
        "orphan_events": conn.execute(
            orphan_event_sql + " AND e.ts>=?",
            (orphan_event_cutoff,)).fetchone()[0],
    }
    missing = {
        "open_missing_due": open_count("AND due IS NULL"),
        "open_missing_source_ts": open_count(
            "AND source_ts IS NULL"),
        "open_missing_definition_of_done": open_count(
            "AND (definition_of_done IS NULL "
            "OR definition_of_done='')"),
        "false_overdue_historical_total": one(false_overdue_sql),
        "orphan_events_historical_total": one(orphan_event_sql),
    }
    job_age_hours = {}
    stale_detail = []
    stale_jobs = never_run = 0
    for job in schedule.get("jobs", []):
        row = conn.execute(
            "SELECT MAX(ran_at) FROM job_runs "
            "WHERE job=? AND status='ok'", (job["name"],)).fetchone()
        last = parse_dt(row[0]) if row else None
        if last is None:
            job_age_hours[job["name"]] = None
            never_run += 1
            continue
        age_h = (now - last).total_seconds() / 3600
        job_age_hours[job["name"]] = round(age_h, 2)
        if age_h > 2 * job["cadence_hours"]:
            stale_jobs += 1
            runs = [parse_dt(r[0]) for r in conn.execute(
                "SELECT ran_at FROM job_runs WHERE job=? "
                "AND status='ok' ORDER BY ran_at", (job["name"],))]
            intervals = [(b - a).total_seconds() / 3600
                         for a, b in zip(runs, runs[1:])]
            median_iv = (round(statistics.median(intervals), 2)
                         if intervals else None)
            stale_detail.append({
                "name": job["name"],
                "age_hours": round(age_h, 2),
                "cadence_hours": job["cadence_hours"],
                "threshold_hours": 2 * job["cadence_hours"],
                "median_interval_hours": median_iv,
                "structural": bool(median_iv is not None and
                                   median_iv > 2 * job["cadence_hours"]),
            })
    violations["stale_expected_jobs"] = stale_jobs
    missing["expected_jobs_never_run_ok"] = never_run

    triage = conn.execute(
        "SELECT MAX(ran_at) FROM job_runs "
        "WHERE job='hourly-triage' AND status='ok'").fetchone()
    last_triage = parse_dt(triage[0]) if triage else None
    newest = conn.execute(
        "SELECT MAX(predicted_at) FROM predictions").fetchone()
    newest_pred = parse_dt(newest[0]) if newest else None
    violations["predictions_stale_vs_last_triage"] = int(
        last_triage is not None and (
            newest_pred is None
            or newest_pred < last_triage - timedelta(seconds=60)))
    fresh_since = now - timedelta(hours=prediction_fresh_hours)
    missing["open_without_fresh_prediction"] = conn.execute(
        "SELECT COUNT(*) FROM items i WHERE i.status IN (%s) "
        "AND NOT EXISTS (SELECT 1 FROM predictions p "
        "WHERE p.item_id=i.id AND p.predicted_at>=?)"
        % ",".join("?" * len(OPEN_STATUSES)),
        (*OPEN_STATUSES,
         fresh_since.strftime("%Y-%m-%dT%H:%M:%S"))).fetchone()[0]
    open_total = open_count()
    gap = ("(due IS NULL OR source_ts IS NULL "
           "OR definition_of_done IS NULL OR definition_of_done='')")
    all_gap = ("(due IS NULL AND source_ts IS NULL "
               "AND (definition_of_done IS NULL "
               "OR definition_of_done=''))")
    missing_any = open_count("AND " + gap)
    missing_all = open_count("AND " + all_gap)
    rate = lambda n: (round(n / open_total, 4)
                      if open_total else None)
    completeness = {
        "open_total": open_total,
        "missing_due_rate": rate(missing["open_missing_due"]),
        "missing_source_ts_rate": rate(
            missing["open_missing_source_ts"]),
        "missing_definition_of_done_rate": rate(
            missing["open_missing_definition_of_done"]),
        "missing_any": missing_any,
        "missing_any_rate": rate(missing_any),
        "missing_all": missing_all,
        "missing_all_rate": rate(missing_all),
        "fully_specified": open_total - missing_any,
        "fully_specified_rate": rate(open_total - missing_any),
    }
    triage_runs_in_window = conn.execute(
        "SELECT COUNT(*) FROM job_runs WHERE job='hourly-triage' "
        "AND status='ok' AND ran_at>=?",
        (fresh_since.strftime("%Y-%m-%dT%H:%M:%S"),)).fetchone()[0]
    without_fresh = missing["open_without_fresh_prediction"]
    cov_open = open_total  # same OPEN_STATUSES definition
    with_fresh = cov_open - without_fresh
    max_coverable = min(cov_open,
                        prediction_cap * triage_runs_in_window)
    floor_without = cov_open - max_coverable
    prediction_coverage = {
        "open_total": cov_open,
        "with_fresh": with_fresh,
        "without_fresh": without_fresh,
        "fresh_rate": (round(with_fresh / cov_open, 4)
                       if cov_open else None),
        "fresh_window_hours": prediction_fresh_hours,
        "triage_runs_in_window": triage_runs_in_window,
        "prediction_cap_per_run": prediction_cap,
        "max_coverable": max_coverable,
        "floor_without_fresh": floor_without,
        "excess_without_fresh": without_fresh - floor_without,
    }
    freshness = {
        "job_age_hours": job_age_hours,
        "stale_jobs": stale_detail,
        "newest_prediction_age_hours": (
            round((now - newest_pred).total_seconds() / 3600, 2)
            if newest_pred else None),
    }
    return {"ok": all(v == 0 for v in violations.values()),
            "violations": violations, "missing": missing,
            "completeness": completeness, "freshness": freshness,
            "prediction_coverage": prediction_coverage}
