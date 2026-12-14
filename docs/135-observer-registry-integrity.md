# Observer registry integrity (v1.138.0)

Constant served: user (P00). Proof hole named: observer
independence claim validity in modules/observer.py (docs/91
core), a different parent from auth gate (docs/134) and soul
proxy (docs/133). Classification: Update, not Evolution; gate
hardening is detached accumulation (docs/87/88), not phase-one
progress. Inventory increment: none observed (real inventory
stays approximately zero). Owner time this cycle: 0 minutes;
no queue addition.

## Premise attack
- Premise: same-family observers count as one correlated vote,
  never as independent confirmation. Counterexamples measured
  2026-12-15: the OBSERVERS registry was a plain mutable dict;
  flipping metacognition independent to True moved coverage of
  a self-only item from 0.0 to 1.0, and adding a fake observer
  with independent True did the same. The independence claim
  rested on nobody mutating a global. Fate: fallen.
- Premise: degenerate shapes fail loudly or read unmeasured.
  Counterexamples: coverage("abc") and coverage([42]) crashed
  with AttributeError; a bare-string observers="owner" silently
  iterated characters and read 0 covered; an unknown observer
  name was silently dropped, hiding a broken pipeline behind a
  lower fraction; classify_layer disappeared_with_regime="no"
  read surface by truthiness; vocabulary_gaps("abc", ["a"])
  reported per-character gaps; observe accepted a blank target,
  observed_at=None with claim_allowed True, and a bool value;
  unhashable observer/resolution crashed with TypeError.
  Fate: fallen.
- Premise: non-numeric observed values are legitimate.
  Counterargument: value="high" with evidence is recorded
  practice (docs/110 test) and stays allowed; bool is not a
  measurement (the module's own _finite_number rule). Fate:
  survived for strings, fallen for bool.
- Premise: hardening raises soul/proof degrees. Counterargument:
  observer field effect is unmeasured; degrees are held
  constants. Fate: fallen; degrees held soul 81 / vessel 90 /
  proof 31.
- Competition: coerce shapes to unmeasured / raise / safest
  verdict. Raise won for registry-adjacent claims (coverage,
  observe, dialogue_gate, vocabulary_gaps): silently reading a
  typo'd observer as uncovered hides the broken pipeline
  (docs/128 precedent). Safest verdict (undecided) kept for
  classify_layer, whose invalid-count path already returns it.
  Registry itself is read-only, not validated per read.

## Change
OBSERVERS and PREMISE_FATES are MappingProxyType at both
levels, with tuple languages/blind_spots. observe requires a
named target, finite observed_at, text evidence, non-bool
value, string observer. coverage requires list/tuple of dicts
with list/tuple observer names, unknown names raise.
dialogue_gate rejects bare-string observers. classify_layer
requires exact bool disappeared_with_regime and a named layer,
else undecided. vocabulary_gaps requires list/tuple/set of
non-blank strings. layer_map resolution must be a string.
Normal shapes unchanged: owner coverage 1.0, self-only 0.0,
value="high" claim allowed, regime test as before.

## Backtest
All-logs definition: callers searched repo-wide; observer.py is
imported only by its test, no starter caller. Degenerate shapes
above now raise or read undecided; valid shapes unchanged.
Labeled thought data: this doc's premise fates
(fallen/fallen/survived-in-part/fallen).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
