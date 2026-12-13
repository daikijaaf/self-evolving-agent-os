# Extractor attribution integrity (v1.104.0)

Cycle accounting: constant user (P00). Proof hole named: docs/100
required a brain to be named, but the reverse direction stayed open:
a declarative-fallback score could still be issued under a brain's
name, corrupting the brain comparison that core migration (docs/98,
brains are replaceable, compare named brains on one frozen set)
depends on, and the pending one-shot measurement on new frozen
human gold. Measurement pre-registered: the three shapes below must
all be refused and partial fallback must be quantified in the score
object; falsifier: any shape still scores under a brain name, then
rollback. Inventory units added: 0. Owner minutes requested: 0
(no queue addition). Degrees held: soul 81, vessel 90, proof 31.
Update, not Evolution. No consultation with another AI this cycle.

## Measured before (all three scored 1.0 under a brain name)

- Ghost brain: score_frozen with brain_id="ghost-brain" and no
  brain returned precision/recall 1.0, brain_id "ghost-brain";
  the declarative fallback made every prediction.
- Brain always raising: fallbacks=5 of n=5, precision/recall 1.0,
  brain_id recorded. The brain contributed zero predictions.
- Brain always returning an invalid label: same shape, 1.0 under
  its brain_id with zero brain predictions.

## Premise attack

- Premise: the fallbacks field is enough disclosure. Counterexample
  measured above: headline precision/recall plus brain_id is what
  gets quoted and compared; a brain that was down for the whole
  one-shot scoring run records as a perfect brain. Fate: fallen.
- Premise: refuse any fallback at all. Counterargument: partial
  fallback is the designed resilience of the core (docs/99); a
  mixed score is a legitimate system score if its attribution is
  quantified, and refusing it would waste the frozen set on a
  transient failure. Fate: fallen; zero-prediction refusal plus
  quantified partial attribution survived.
- Premise: report a brain-only subset metric instead. Counterexample:
  the subset excludes exactly the rows the brain failed on, so the
  harder rows leave the denominator and the subset inflates.
  Fate: fallen.
- Premise: a ghost brain_id is harmless metadata. Counterexample
  measured above; it is the symmetric hole to docs/100's unnamed
  brain. Fate: fallen.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall remains unmeasured until scored once on new frozen
  human gold with a named brain; owner labeling, decision stays
  with the owner (why_owner recorded in docs/100). Duplicate lines
  under distinct ids and class balance remain undecided (docs/100),
  not added unmeasured.

## Implemented

- modules/declarative_extractor.py: extract refuses a brain_id
  with no brain; score_frozen refuses a brain that made zero
  predictions (all rows fell back) instead of issuing a declarative
  score under its name. Every score now carries brain_predictions,
  fallback_rate, and attribution ("declarative", "brain", or
  "brain+declarative_fallback").
- Tests: 2 new (ghost attribution refused in extract and
  score_frozen; zero-prediction brains refused, partial fallback
  quantified), 10 total in the module, all passing.

## Measured after

- Three degenerate shapes: 3/3 refused with named reasons.
- Partial fallback (2 of 4 brain predictions): scores with
  brain_predictions=2, fallback_rate=0.5,
  attribution="brain+declarative_fallback".
- Backtest over the repo: no other caller of extract or
  score_frozen exists outside the module tests, so nothing
  breaks; the synthetic frozen set still scores as before.
- Competition idea recorded, not run: when human gold exists,
  compare brains only at equal attribution (brain vs brain,
  system vs system); a comparison across different fallback
  rates is a comparison of different systems, not of brains.

## Decision

Ship the attribution guard; keep proof 31. The next step on this
hole is unchanged: new frozen human gold, owner labeling cost,
decision stays with the owner.
