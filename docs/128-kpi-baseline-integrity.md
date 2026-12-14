# KPI baseline integrity (v1.131.0)

Constant served: user (P00). Proof hole named: KPI measurement
validity in modules/kpi_baseline.py; the module whose own rule is
"unknown baselines stay unknown (None), never zero" reported
failed measurements as measured. Classification: Update, not
Evolution; gate hardening is detached accumulation (docs/87/88),
not phase-one progress. Inventory increment: none observed.
Owner time this cycle: 0 minutes; no queue addition.

## Premise attack
- Premise: kpi_report status "measured" means a measurement
  exists. Counterexamples measured 2026-12-15: value NaN, "high",
  True, and -3 backlog all reported measured; a typo'd KPI name
  was silently dropped, reading unmeasured forever while the
  caller believed it recorded. Fate: fallen.
- Premise: rate() returns a subset rate or None. Counterexamples:
  rate(NaN,10)=NaN, rate(inf,inf)=NaN, rate(-5,10)=-0.5,
  rate(15,10)=1.5, rate(True,True)=1.0. Fate: fallen.
- Premise: funnel/cluster/derivative/accumulation checks detect
  broken counting. Counterexamples: funnel NaN stage gave
  conversions [NaN, NaN] with bottleneck the NaN stage and no
  violation; negative stage gave conversion -0.05, no violation;
  cluster negative count gave top_share 2.0; derivative NaN
  propagated NaN deltas; accumulation [1, NaN, 0] read
  monotonic=True (all NaN comparisons False). Fate: fallen.
- Premise: ablation_plan/recovery_test take the shapes named.
  Counterexamples: ablation_plan("cost") planned disabling c, o,
  s, t per character, duplicates coexisted; recovery_test wrote
  NaN as a non-standard JSON token and restored it as state.
  Fate: fallen.
- Premise: hardening this module raises proof. Counterargument:
  no caller outside tests, real KPI values remain mostly
  unmeasured, a finite-but-wrong value still reads measured.
  Fate: fallen; proof 31 held.
- Competition: coerce-to-None / raise-all / safest-verdict.
  Raise won: these are measurement inputs, and silently mapping
  NaN to None would hide a broken measurement pipeline behind
  honest-looking unmeasured; the caller must fix the shape.
  None remains the only unmeasured marker.

## Change
One _finite/_count guard (finite, non-bool, >= 0) on every
numeric entry point; rate KPIs bounded to [0, 1] with an explicit
RATE_KPIS set; unknown KPI names raise; funnel stage and ablation
component names non-blank and canonically unique; recovery_test
allow_nan=False. Normal shapes unchanged, including None =
unmeasured and denominator 0 = None.

## Backtest
All-logs definition: callers searched repo-wide; kpi_baseline
imported only by its test. Degenerate shapes above all raise
after the change; recorded valid shapes unchanged; 497 module
tests pass. Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
