# 139 Dimension-frame proof-cap integrity (v1.142.0)

Constant: user P00 (a proof cap that can be minted by shape
tricks lets claims outrun proof and spends owner trust).
Proof hole: dimension-frame claim validity, different parent
from thinking harness (docs/138). Measurement: adversarial
shape probes against modules/dimension_frame.py. Falsifier:
any probe still claims, or a normal-shape verdict changes.

## Premise attack (measured 2026-12-15 11:29 JST cycle)

Premises attacked: (1) set() is the only door — fallen:
writing readings["proof"] = DimensionReading(5.0, 5.0, "")
directly minted proof_cap 25.0 and claim_allowed(20) returned
allowed; a bogus axis counted toward measured 2/20; a NaN
reading reported proof_cap NaN; a non-reading crashed
coordinate(). (2) Value-without-evidence refused — fallen for
whitespace-only and non-text evidence (123), bool and string
values/credibility ("0.9" set proof 0.9), string source_ts.
(3) Pseudo organs never felt — fallen: felt/conscious could
be set True and coordinate() reported them. (4) Registries
fixed — fallen: DIM_IDS.append made 21 axes, COUPLINGS
mutation erased a strong coupling from the audit.
(5) Activation priced by measurement — fallen: NaN
uncertainty read calm (13/20), unanimous="no" activated
incubation axes, blank task planned. Counterexample kept:
NaN/inf through set() already refused; normal verdicts
unchanged. Semantic quality of evidence survives undecided:
shape is checked, truth is not.

## Fix

One _unit guard (finite non-bool in [0,1]) for value,
credibility, claim strength and activation inputs;
_validate_reading re-run in coordinate() so direct mutation
cannot mint a cap; evidence non-blank text when a value is
present; felt/conscious must be exactly False; DIM_IDS a
tuple, COUPLINGS a mapping proxy; activate validates task,
budget, stuck count, unanimous exact bool. Backtest: callers
are tests plus mind_rebuild frame_plan with normal shapes.

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured.
