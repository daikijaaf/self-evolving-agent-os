# Orphan events: parsed item_id was half fiction (v1.72.0)

Gap: the invariant gate checked orphan labels, but the event
ledger's item_id is regex-parsed from free-text audit detail and
was never checked.

Dialectic:
- Premise "orphan labels cover referential integrity" fell:
  labels are written with a validated item_id, events are parsed
  text. Live aggregates 2026-12-12: 252 of 502 non-null event
  item_ids pointed at no item (239 thought-add, 13 job), while
  orphan_labels read 0 and orphan predictions read 0.
- Premise "the parse is safe because ids are explicit" fell:
  thought-add detail is "thought #N ... item #M"; the old regex
  took the first "#N", the thought id. The 83 thought-add events
  whose thought id happened to equal an item id linked to that
  unrelated item, undetectable as orphans. Job detail matched
  kind words in counts ("risk 5 ...").
- Competition: (A) fix parse only, history stays unmeasured;
  (B) orphan events as permanent violation, ok unreachable under
  append-only (the false-overdue trap, docs/66); (C) fix parse
  to explicit references only ("item #N" anywhere, leading
  "kind N:" / "#N:") + violation inside a 7-day window +
  all-time total in missing. C won.

Implemented: core.audit parse narrowed; check_invariants gains
violations.orphan_events (orphan_event_window_days=7) and
missing.orphan_events_historical_total. Predictions not gated:
validated write path, live orphans 0; gate if that changes.
VERSION file also corrected (lagged at 1.70.0 since v1.71.0).

Backtest (live copy, aggregates only): orphan_events 252,
historical 252, all other violations unchanged. The gate is red
on this until the pre-fix rows age past the window; that is the
honest state, not a regression. New events link only explicit
references, pinned by tests. 295 starter tests pass. Proof 31
held: a linkage defect found and closed is vessel repair, not
capability evidence.
