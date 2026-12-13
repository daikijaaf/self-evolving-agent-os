# Holdout confirmation integrity (v1.114.0)

Cycle accounting: constant user (P00). Proof hole named: holdout
confirmation validity, a different parent from observer (docs/110),
inventory (docs/109), judge agreement (docs/108) and the extractor
run capped in docs/107. The unknown-task A/B set is frozen and ready
(docs/98); when it is scored, this registry is what makes the score
a one-time confirmation instead of selection. If invalid shapes can
discover or confirm, that future measurement is void before it runs.
Inventory units added: 0. Owner minutes requested: 0 (no queue
addition). Degrees held: soul 81, vessel 90, proof 31. Update, not
Evolution. No consultation with another AI this cycle.

## Measured before

Run directly against modules/holdout_discipline.py and the duplicate
implementation in starter/chief/crucible.py (both, because fixing one
leaves the other as the evasion route): negative p-value rejected as
a discovery in both; alpha=2 / q=2 rejected p=0.9; BH with a NaN
p-value kept both hypotheses (NaN sorting puts it where the step-up
threshold passes); bool False counted as p=0 and rejected;
expected_false_discoveries(-100) returned -5.0; validate_split
called an empty holdout ok/disjoint, and " h1 " / 1 vs "1" disjoint
from "h1" / 1 although the frozen hash already treats 1 and "1" as
the same id; ClaimRegistry confirmed an empty claim key against an
empty holdout with result None, confirmed blank ids, and after a
confirmation at f1=0.5, respelling the key as " claim " or "CLAIM"
registered and confirmed again at f1=0.99; mutating the result dict
after confirm rewrote the stored result to 0.99.

Falsifier pre-registered: any shape above still discovering,
returning ok/disjoint, or confirming means rollback.

## Dialectic and premise attack

- Thesis: callers pass real p-values and honest keys; validation is
  ceremony. Antithesis: NaN is what a failed upstream measurement
  produces, and BH turned it into keeping everything; the registry's
  whole job is that re-testing cannot pass, yet a whitespace respell
  re-ran it. Synthesis: finite probabilities only at discovery
  boundaries, canonical claim identity, non-empty holdout and
  result at confirmation, in both implementations.
- Premise: claim keys are case-sensitive identities. Attack: a claim
  key is a human label ("extractor-v2"), not a machine id; "Claim"
  vs "claim" is one claim respelled. Fate: fallen; keys canonicalize
  strip+casefold. Counter-premise for holdout ids: "H1" vs "h1" may
  be distinct machine items, so ids keep case and only strip;
  a case-insensitive source system would still slip overlap past
  validate_split. Fate: undecided, recorded, not claimed covered.
- Premise: an empty result confirming is harmless because the
  confirmation is consumed. Attack: it burns the one shot on
  nothing and records confirmed=True with no measurement, the exact
  unmeasured-as-claimed inversion. Fate: fallen; empty results are
  refused before consumption, so a real result can still confirm.
  0 and False are results and still confirm.
- Premise: this closes the unknown-task proof hole. Fate: fallen.
  No unknown-task score was run; advantage stays undecided
  (docs/98). This only stops shape-based voiding of that future
  measurement. Alias keys ("claim2") still evade, as alias families
  do in docs/109; registry-issued claim ids stay undecided.
- Compatibility cost, stated: frozen hashes change only for ids
  with surrounding whitespace or duplicates; claim keys already
  stored non-canonical in a starter DB will not match their
  canonical form at confirm. No in-repo caller stores such keys
  (grep: cli, eval, example, tests all use canonical keys/ids).

## Competition idea

One shared implementation imported by both modules/ and starter/
vs mirrored guards in both. Shared wins on divergence, mirrored
wins now because starter is copy-paste standalone by design
(steal_in_10_minutes) and modules/ must not depend on starter/.
Revisit if a third copy appears; the tests now pin both to the
same shapes.

## Implemented

_probability/_canonical_ids/_claim_key/_result_present guards in
modules/holdout_discipline.py and starter/chief/crucible.py:
p-values in [0,1], alpha/q in (0,1], bool refused; empty holdout
not ok/disjoint and not registrable; blank ids refused; split
identity str+strip matching the hash; claim key strip+casefold;
empty result refused without consuming; stored result deep-copied
(modules). Backtest: 145 commits in repo, callers grepped (cli,
eval, benchmark, example, tests); normal shapes unchanged
(bonferroni/BH examples, no-signal worlds 20.38 naive / 0.12 BH
per world in modules, 20.375 / 0.125 in starter, identical to
before); 444 module tests and 296 starter tests pass.
