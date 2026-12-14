# Acceleration claim integrity (v1.130.0)

Constant served: user (P00). Proof hole named: speed/evolution
claims in modules/acceleration.py; the module whose own rule is
"claim speedup only from measured elapsed" accepted unmeasured
shapes as measured. Classification: Update, not Evolution; gate
hardening is detached accumulation (docs/87/88), not phase-one
progress. Inventory increment: none observed. Owner time this
cycle: 0 minutes; no queue addition.

## Premise attack
- Premise: evolution_cycle claims evolution only for a measured
  gate-passing cycle. Counterexamples measured 2026-12-14:
  evidence="no" claimed evolution (truthiness), proof_holes_closed
  True and 1.5 claimed, measured_minutes NaN claimed with
  evidence_per_minute NaN and fastest_cycle crowned the NaN cycle
  fastest, inf minutes claimed, -5 minutes claimed with negative
  rate, True minutes claimed as 1.0. Fate: fallen.
- Premise: promotion/competition/judge gates compare evidence.
  Counterexamples: trained_model_gate baseline=-inf promoted,
  n=200.5 promoted; competition evidence NaN and inf both won;
  parallel_third_party counted " Claude " and "claude" as two
  independent families, valid=True, and NaN scores gave mean NaN
  with valid=True. Fate: fallen.
- Premise: plans are safe to run. Counterexamples:
  parallel_plan max_workers=0 looped forever (empty wave, pending
  never shrinks; measured by timeout kill), duplicate task ids
  coexisted in one wave, bare-string depends_on iterated per
  character; mass_generation_plan budget=inf/nan crashed,
  negative cost gave affordable=-100, synthetic_isolated="no"
  passed through as isolation; credibility_depth NaN gave depth
  standard with NaN priority, negative budget gave negative cost;
  small_proof_loop ranked -5 minutes first; immediate_correction
  NaN weight returned 1.0; adaptive_interval NaN returned max;
  fast_failure inf discarded; measure_unmeasured_first
  measured="no" crashed the sort. Fate: fallen.
- Premise: hardening this module raises proof. Counterargument:
  no caller outside tests, real cycle times and judge
  independence remain unmeasured, alias families still evade
  canonical identity. Fate: fallen; proof 31 held.
- Premise: exact-bool-only flags (docs/119) apply here.
  Counterexample: the recorded caller shape uses int 1/0 gates
  (test_evolution_cycle_fastest_minimum). Fate: fallen for this
  module; flags accept exactly True/1 and False/0/None, strings
  never. Competition coerce-all / raise-all / safest-verdict:
  raise for plan/gate inputs, safest verdict (not evolution) for
  evolution_cycle, matching docs/119/124.

## Change
One _finite guard (finite, non-bool), one _flag definition,
canonical judge family (strip+casefold), unique non-blank ids,
positive-int max_workers, finite/range checks on every numeric
entry point. Normal shapes unchanged, including int 1/0 gates.

## Backtest
All-logs definition: callers searched repo-wide; acceleration
imported only by its test (neural/kpi "acceleration" hits are
unrelated names). Degenerate shapes above all reject or read
not-evolution after the change; recorded valid shapes unchanged.
Degrees held soul 81 / vessel 90 / proof 31. No consultation
with another AI this cycle.
