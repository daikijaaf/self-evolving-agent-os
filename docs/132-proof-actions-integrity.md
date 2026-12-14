# Proof-actions integrity (v1.135.0)

Constant served: user (P00). Proof hole named: calibration /
proof-degree measurement validity in modules/proof_actions.py,
the module that scores the calibration, blind-suite, and
field-trace gaps. Classification: Update, not Evolution; gate
hardening is detached accumulation (docs/87/88), not phase-one
progress. Inventory increment: none observed (real inventory
stays approximately zero). Owner time this cycle: 0 minutes; no
queue addition.

## Premise attack
- Premise: refusing small n makes calibration_error honest.
  Counterexamples measured 2026-12-15: 40 pairs with NaN
  probability returned 0.0, perfect calibration, because NaN
  falls in no bucket; p=2 likewise 0.0; bins=0 and bins=-1
  likewise 0.0. A failed measurement read as the best possible
  score. Fate: fallen.
- Premise: wilson bounds are always an interval in [0, 1].
  Counterexamples: wilson(NaN, 20) returned (0.0, 1.0);
  wilson(5, -20) returned (0.0, -0.103), inverted; k>n and
  k<0 crashed with a math domain error. Fate: fallen.
- Premise: eligibility refusals cover circularity. Counter-
  examples: horizon_passed="no" was eligible; a blank due
  string passed; basis "Overdue" and zero-width "over<ZWSP>due"
  evaded the circular-basis refusal. Fate: fallen. Exact status
  spelling ("Done" -> outcome_unknown) is the safe direction;
  fate survived, kept exact.
- Premise: rates and degrees are bounded by construction.
  Counterexamples: field_trace lateral_yield 2.5, gate_pass_rate
  2.25, negative counts giving rate -0.75, bare-string dimensions
  counted per character; proof_degree degree 500, and -70 with a
  negative weight. Fate: fallen.
- Premise: a frozen suite cannot change after freezing.
  Counterexample: the case list stayed mutable, so score()
  scored mutated cases under the original hash; duplicate cases
  double-counted n and narrowed the Wilson interval. Fate:
  fallen.
- Premise: hardening raises proof. Counterargument: callers are
  the test and the semi-blind starter suite; real calibration
  remains 2/200 resolved and field yield unmeasured. Fate:
  fallen; degrees held soul 81 / vessel 90 / proof 31.
- Competition: coerce degenerate shapes to unmeasured / raise /
  safest verdict. Raise won for measurement functions (coercing
  NaN to None hides a broken pipeline behind honest unmeasured,
  docs/128); safest verdict won for eligibility (a claim to
  classify, not a pipeline to crash, docs/131).

## Change
Finite non-bool guards with range checks on every numeric entry
point: pairs p in [0,1], y in {0,1}; eps in (0, 0.5); bins a
positive int; wilson counts with 0<=k<=n and positive finite z;
field-trace counts with survived<=generated, passed<=total,
dimensions ints in 1..20; proof_degree scores in [0,100],
weights positive, non-empty components. Eligibility: horizon
exactly True/1, due a non-blank string, basis canonical identity
(NFKC + format-char strip + casefold) over string/dict/list
shapes, non-dict inputs take named reasons. FrozenSuite rejects
duplicate cases and re-checks the hash at score time; the hash
of the recorded semi-blind suites is unchanged (verified against
the pre-change module). Normal shapes unchanged.

## Backtest
All-logs definition: callers searched repo-wide; proof_actions
is imported only by its test and starter/eval/
paraphrase_semiblind_v2.py (FrozenSuite, unique cases, hash
identical before/after). Degenerate shapes above all raise or
take a named refusal after the change; valid shapes unchanged.
Labeled thought data: this doc's premise fates
(fallen/fallen/fallen+survived/fallen/fallen/fallen).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
