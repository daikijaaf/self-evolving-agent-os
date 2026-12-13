# Observer numeric integrity (v1.113.0)

Cycle accounting: constant user (P00). Proof hole named: observer
claim validity (docs/91), a different parent from inventory
(docs/109), judge agreement (docs/108) and the extractor run
capped in docs/107. The observer governor decides whether
observation keeps spending owner time; its continue/stop output
and observe's claim_allowed are claims, so invalid inputs must
not produce them. Inventory units added: 0. Owner minutes
requested: 0 (no queue addition). Degrees held: soul 81,
vessel 90, proof 31. Update, not Evolution. No consultation
with another AI this cycle.

## Measured before

Run directly against modules/observer.py: whitespace-only
evidence returned claim_allowed True; value NaN and inf
returned status observed, claim_allowed True; effect_estimate
NaN reported observation effect "estimated"; bool timestamps
(True/False) produced lag_seconds 1; governor returned
"continue" for cost NaN, decision value NaN, decision value
inf, and cost -100 (NaN compares False against every bound, so
cost > value never fires); cycles_without_change as a string
raised TypeError instead of a governed answer; classify_layer
called 5 survived of 3 total "instinct-near" and -1/3 a regime
ratio. Twelve degenerate shapes, all claiming or continuing.

Falsifier pre-registered: any shape still returning
claim_allowed, "continue", "estimated" or "instinct-near"
means rollback.

## Dialectic and premise attack

- Thesis: callers pass sane numbers; validation is ceremony.
  Antithesis: NaN is what a failed upstream measurement
  actually produces, and the governor's whole job is to stop
  spending when value is unmeasured; NaN silently converted
  unmeasured into continue, the exact inversion of docs/91
  (unobserved = unmeasured, never claimed). Synthesis: finite
  non-bool numbers only at claim boundaries; invalid governor
  inputs return measure_first, the existing unmeasured answer,
  rather than raising or continuing.
- Premise: refusing non-finite values rejects real
  observations. Attack: a real observation can be non-numeric
  ("high") and still claims, tested; NaN/inf are not values a
  state can have, they are missing measurements wearing a
  float. Fate: fallen.
- Premise: this measures observer effect. Fate: fallen. Field
  effect, coverage in operation and decision change remain
  unmeasured; this only stops shape-based claims. Coverage
  duplicate-item inflation and unknown-observer silence were
  also measured (same covered item x10 = fraction 1.0; ghost
  observers ignored) and stay undecided: item identity is not
  defined yet, and unknown names underclaim, the safe direction.
- Counterexample checked: negative decision value and
  negative cost are not "cheap observation", they are sign
  errors; measure_first, not continue.

## Competition idea

Typed measurement objects (value+unit+provenance) at every
claim boundary vs per-function finite checks; typed objects
win when a second module needs the same guard, per-function
checks win now on cost. Revisit if a third module grows one.

## Implemented

_finite_number guard in modules/observer.py: observe refuses
blank evidence, NaN/inf value, non-finite effect estimate,
bool/non-finite timestamps; governor measure_first on invalid
cost/value/cycles; classify_layer undecided on impossible
regime counts. Backtest: no in-repo caller outside tests
(grep), normal shapes unchanged (string value claims,
governor 1<5 continues, 5/5 instinct-near).
