# Hierarchy gate integrity (v1.126.0)

Constant served: user (P00). Proof hole named: the delegation /
verification gate that bounds depth, budget share and judge
independence. Classification: Update, not Evolution; gate
hardening is detached accumulation (docs/87/88), not phase-one
progress. Inventory increment: none observed; third-party
application count remains unmeasured/near zero.

## Premise attack
- Premise: delegate_check fails closed. Counterexample measured
  2026-12-14: depth=NaN, depth=-5, depth=True, budget=NaN with
  spent=1e9, spent=NaN all returned allowed=True (5/5), because
  NaN comparisons are False and no finiteness guard existed.
  Fate: fallen.
- Premise: judge independence is identity-based. Counterexample:
  judge_family=" Claude " vs author "claude" verified=True, and
  judge_family="" also verified. Fate: fallen.
- Premise: a handoff budget is a measurement. Counterexample:
  budget=NaN is truthy, so Handoff.validate() returned valid.
  Fate: fallen.
- Premise: arbitration safety veto reads violations. Counter-
  example shape: safety_violations="no" (truthy, vetoed by luck)
  and evidence_score=NaN entered max() comparison. Fate: fallen
  as a measurement claim; invalid shapes are unmeasured, not zero.

## Fix
Both copies (modules/hierarchy.py, starter/chief/hierarchy.py):
finite non-bool non-negative guards for depth (integer), budget,
spent and handoff budget; canonical family identity (NFKC,
format chars removed, strip, casefold) for judge/author/attacker,
empty judge is no judge; arbitrate branches with invalid safety
or score shapes cannot win. Alias families (different names, same
model) still evade: undecided.

## Backtest (all-logs definition, anonymized aggregates)
Degenerate probe set re-run after fix: 0/8 allowed/verified in
both copies; valid delegation and independent-judge cases still
pass. Skill-sync last-50 measured before commit: 44/44 accounted
(100%, waived 0) - the >=90% accounted threshold is now measured,
sync-only also 100% in this window. VERSION lagged CHANGELOG
(1.124.0 vs 1.125.0); corrected to 1.126.0 with this release.
Degrees held soul 81 / vessel 90 / proof 31.

## Competition idea (not run)
Same degenerate probe set against a second-family implementation
of delegate_check, scored blind; disagreement shapes become new
probe cases. Cost: one cycle; owner time: zero unless shapes
disagree on standing-stop routing.
