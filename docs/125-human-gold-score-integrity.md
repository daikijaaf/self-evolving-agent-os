# Human-gold score/export integrity (v1.128.0)

Constant served: user (P00). Proof hole named: human_gold
measurement itself; agreement was hardened in docs/108, but
score/blind/export still minted evidence. Classification:
Update, not Evolution; gate hardening is detached accumulation
(docs/87/88), not phase-one progress. Inventory increment:
none observed. Owner time this cycle: 0 minutes; no queue
addition.

## Premise attack
- Premise: n_gold counts human judgments. Counterexample
  measured 2026-12-14: one gold row duplicated 100 times gave
  n_gold=100, precision=recall=1.0. Fate: fallen.
- Premise: the queue prediction scored is the recorded one.
  Counterexample: duplicate queue ids, last wins, flipped
  "none" to "action" and scored perfect. Fate: fallen.
- Premise: labels are KINDS. Counterexample: gold "Action" and
  predicted "ACTION" silently became fp+fn numbers instead of
  a data error; export laundered kind "bogus" into a clean
  gold set, duplicates included. Fate: fallen.
- Premise: a gold id missing from the queue is an abstention.
  Counterexample: score([], gold) fabricated recall 0.0 from a
  join mismatch. Fate: fallen.
- Premise: ids are identity. Counterexample: True collided
  with id 1 in blind_queue (item silently hidden) and in
  agreement (shared=1); mixed str/int ids crashed agreement's
  sort. Fate: fallen.
- Premise: hardening this raises proof. Counter: no new human
  labels exist; degree inputs unchanged. Fate: fallen;
  proof 31 held. Caller-asserted provenance (that rows really
  came from a human) remains undecided, as in docs/113.

## Fix
Typed id identity (str/int only, bool/blank/unhashable refused,
"1" != 1) shared by blind_queue, agreement, score, export and
label resume. Duplicate ids refuse everywhere; gold/predicted
outside KINDS refuse; gold ids absent from the queue refuse
instead of fabricating an abstention; export_rows validates
before writing; agreement sorts mixed ids by repr and reports
original ids in disagreements.

## Backtest (all-logs definition, anonymized aggregates)
Degenerate probe set re-run after fix: all shapes refused;
normal paths unchanged (kappa 1.0 two-class, P/R 1.0, blind
strips predictions). Full module suite: 491 tests pass
(includes one untracked other-workstream test file, not
committed). Degrees held soul 81 / vessel 90 / proof 31.

## Competition idea (not run)
Same degenerate probe set against a second-family labeling
tool's scoring path, scored blind; disagreement shapes become
new probe cases. Cost: one cycle; owner time: zero unless a
shape disagrees on what counts as a human judgment.
