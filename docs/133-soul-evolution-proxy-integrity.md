# Soul-evolution proxy integrity (v1.136.0)

Constant served: user (P00). Proof hole named: soul-degree proxy
measurement validity in modules/soul_evolution.py, the module
behind the soul 81 claim, a different parent from proof actions
(docs/132) and inventory (docs/131). Classification: Update, not
Evolution; gate hardening is detached accumulation (docs/87/88),
not phase-one progress. Inventory increment: none observed (real
inventory stays approximately zero). Owner time this cycle: 0
minutes; no queue addition.

## Premise attack
- Premise: a labeled, capped proxy cannot inflate the soul claim.
  Counterexamples measured 2026-12-15: compliance_proxy returned
  compliance 1.1 for corrections=-10, -1.0 for corrections above
  events, NaN for NaN corrections, 0.99 for corrections=True,
  a scored rate for fractional corrections 13.5, and 1.0 perfect
  compliance for events=inf; events=0 crashed with
  ZeroDivisionError instead of reading unmeasured. The cap (70)
  bounded the degree component, not the proxy number a reader
  quotes. Fate: fallen.
- Premise: the recorded register is a fixed measured aggregate.
  Counterexample: REGISTER was a mutable module global; setting
  REGISTER["corrections"]=0 made compliance_proxy() read 1.0
  perfect compliance with no measurement behind it. Fate: fallen.
- Premise: owner-link unmeasured labeling is honest regardless of
  input. Counterexamples: corrected_outcomes echoed -5, NaN, and
  "11" verbatim beside the unmeasured label. Fate: fallen.
- Premise: gate_pass_rate counts field traces. Counterexamples:
  a bare string and non-dict entries crashed inside
  self_dialogue; the same claim dict twice counted n=2, the
  duplicate-inflation shape refused for frozen suites in
  docs/132. Fate: fallen. Whether two genuinely identical field
  traces should both count is undecided; refusing exact
  duplicates is the fail-closed side until a trace identity
  exists.
- Premise: hardening raises the soul degree. Counterargument:
  the only caller is the test; field compliance, owner-link hit
  rate, and gate pass rate in lived operation remain unmeasured,
  and degree 81 is a held constant, not derived from components
  (their mean is 80). Fate: fallen; degrees held soul 81 /
  vessel 90 / proof 31.
- Competition: coerce degenerate counts to unmeasured / raise /
  clamp into [0,1]. Raise won for invalid counts (coercing hides
  a broken register pipeline, docs/128; clamping -10 corrections
  to 0 would manufacture perfect compliance). Zero events is
  genuinely unmeasured, following the empty-claims precedent in
  the same module.

## Change
Counts validated as non-bool ints >= 0 with corrections <= events;
zero events returns unmeasured (None proxies); REGISTER is a
read-only mapping; owner-link corrected count validated the same
way; gate_pass_rate requires a list/tuple of dicts and refuses
exact duplicate claims. Normal shapes unchanged: compliance
13/554 = 0.9765, cap 70, degree 81.

## Backtest
All-logs definition: callers searched repo-wide; soul_evolution
is imported only by its test. Degenerate shapes above all raise
or read unmeasured after the change; valid shapes unchanged.
Labeled thought data: this doc's premise fates
(fallen/fallen/fallen/fallen+undecided/fallen).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
