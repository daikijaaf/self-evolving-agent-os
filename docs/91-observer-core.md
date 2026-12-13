# Observer core: placing the observer as a重点核

Owner instruction 2026-12-13: implement placing an observer in
the OS as one core focus, optimize, and reconstruct. Raw owner
scribble is held privately; substance paraphrased generically.
Cross-links: docs/87 (derivative to integral), docs/88 (purpose
function), docs/89 (vision definition).

## Substance adopted

- Omniscience is a direction name, not an arrival point
  (docs/88 asymptote). Knowing and being able differ; effort is
  evidence of walking, not of deficiency. Happiness is a slope
  of walking, not a state. What does not change is direction.
- Regimes change the surface: who decides allocation gets renamed
  (blood, god, status, capital). What survived regime changes
  (hunger, fear of death, offspring, group position, meaning)
  is instinct-near; what disappeared with a regime is surface.
  Instinct and culture are not fully separable; the regime test
  classifies partially and undecided is a valid result.
- Self-communication is placing an observer inside: observing
  self and observed self split, and the observed self is no
  longer the original. Observed and unobserved behaviour differ;
  the unobserved state is by definition unseen, so it is
  unmeasured, never zero, never claimed.
- Self-recognition always lags: the observer sees the past
  state. Language bounds the lag's shape: no word, invisible to
  the inner observer. More languages, more ways of seeing.
- Layer maps from instinct to surface-unit are cut surfaces set
  by resolution, not real strata. Drawing the map changes the
  terrain.

## Implementation: modules/observer.py

- Observer registry: metacognition (seeing eye), supervisor
  (third-person), premise gate (rule tripwire), owner (correction
  wins, human gold), external AI (different family), future
  self (backtest). Each: resolution, languages, lag, blind
  spots, family, independence.
- Observation record: observed vs unobserved distinction
  (unobserved = unmeasured, value None, claim not allowed),
  lag_seconds = observed_at - state_at (future state refused),
  observation effect flagged changes_target with estimate or
  explicitly unmeasured, value requires evidence.
- Dialogue gate consolidated: observer.dialogue_gate wraps the
  single mind_rebuild.self_dialogue implementation and adds
  observer coverage; no independent observer = hypothesis only,
  missing evidence = hypothesis only.
- Coverage audit: fraction of decisions/claims observed by at
  least one independent observer; same-family observers are one
  correlated vote, never N confirmations.
- Layer classification by regime-persistence test; layer_map
  resolution-dependent cuts; vocabulary_gaps register.
- Governor: stop when observation cost exceeds decision change,
  measure first when decision change is unmeasured, stop after
  2 cycles without decision change.

## Reconstruction / optimization

Scattered observer-like mechanisms existed: metacognition
self-dialogue (mind_rebuild), supervisor third-person cycle
(procedure), premise gate (keyword tripwire), owner correction,
competition loop, backtest. Reconstruction: observer.py is the
single registry/entry; it wraps, never duplicates, the dialogue
implementation. soul_evolution's bare `from mind_rebuild import`
(broken outside modules/) was routed to the consolidated import
path. No mechanism was deleted: supervisor and premise gate have
distinct failure modes (cycle truth/form vs text tripwire;
blind 27/80), and deleting either on analogy alone would repeat
the detached-accumulation error in reverse. Deprecation rule:
new observer-like code must register in OBSERVERS and pass the
governor, or it is detached accumulation (docs/87/88).

## Premise attack

- Observer improves decisions: undecided. Field effect
  unmeasured; coverage in field traces unmeasured; decision
  change unmeasured. Mechanism is not proof.
- More observers is better: fallen. Same-family correlation
  and observation cost; three self-family observers are one
  vote (test-measured in coverage audit).
- Quantum/observation analogy transfers literally: fallen.
  Analogy only; the OS claim is the mundane one: records,
  reports, and being reviewed change behaviour, magnitude
  unmeasured.
- Instinct and surface separable: fallen in full. Regime test
  classifies partially; undecided allowed and expected.
- Map layers are real: fallen. Cut surfaces by resolution;
  coarse and fine maps differ, neither is the territory.
- Self-observation lags: survived. Records are past state by
  construction (state_at < observed_at); supervisor lag 1h,
  owner lag unbounded, future-self lag = outcome delay
  (resolvable 0/100 so far).
- Unobserved state claimable: fallen by definition.
- Omniscience as arrival: fallen; direction name (docs/88).

## Scores

Soul 81, vessel 90, proof 31 unchanged. Claim weakened: an
observer core whose field effect, coverage, and decision change
are unmeasured cannot raise vessel as capability. This is an
Update, not Evolution. Next measurement: observer coverage over
real decision traces and decision-change per observer cost,
days to instrument, weeks to score (estimate).
