# Judge-agreement integrity (v1.111.0)

Cycle accounting: constant user (P00). Proof hole named: judge
agreement validity, a different parent from the extractor run
capped in docs/107. Inter-judge agreement measured 56.0%, kappa
0.21 in the framework pilot (docs/98), advantage undecided; any
future agreement number must not be inflatable by file shape.
Inventory units added: 0. Owner minutes requested: 0 (no queue
addition). Degrees held: soul 81, vessel 90, proof 31. Update,
not Evolution. No consultation with another AI this cycle.

## Measured before

human_gold.agreement returned kappa 1.0 on all four degenerate
shapes, run directly:

- Duplicate id in one rater file: dict construction last-wins,
  silently overwriting the earlier label; shared 1, kappa 1.0.
- Both raters using a label outside KINDS ("bogus", 5 rows):
  agreement 1.0, kappa 1.0, because the chance term pe sums over
  KINDS only, so invalid labels contribute agreement but no
  expected chance.
- Single-class shared set (50 rows all "none", both raters):
  pe == 1 mapped to kappa 1.0, claiming perfect reliability from
  a set with zero class variation, where kappa is undefined.
- Cherry-picked overlap: rater A labels 100 rows, rater B labels
  1 matching row; shared 1, kappa 1.0, and the 99 unlabeled-by-B
  rows were invisible in the output.

Falsifier pre-registered: any of the four still returning a
numeric kappa 1.0 after the fix means rollback.

## Dialectic and premise attack

- Thesis: agreement is a descriptive statistic; callers can
  inspect shared counts themselves. Antithesis: the output is
  the claim; a kappa printed without coverage or validity is
  exactly how a 56% judge panel becomes a "reliable" one in a
  summary. Synthesis: refuse invalid shapes, expose coverage,
  report undefined as undefined.
- Premise: refusing invalid labels could reject real gold.
  Counterexample checked: label_interactive only writes KINDS,
  and export writes kind from gold; no in-repo caller produces
  out-of-KINDS labels (grep: one example caller, valid labels).
  Fate: survived for in-repo producers; external files with
  other taxonomies must map labels first, which is the point.
- Premise: kappa None for single-class loses information.
  Attack: agreement 1.0 on 50 identical "none" rows is still
  reported; only the undefined ratio is withheld. Fate: fallen.
- Premise: this measures judge agreement. Fate: fallen. It only
  stops shape-based inflation; agreement at scale on new frozen
  gold remains unmeasured, same owner-gated parent as docs/107
  but a distinct hole (reliability, not extractor recall).
- Same file scored against itself still returns kappa 1.0;
  identity cannot be detected without rater ids. Fate:
  undecided, recorded, not claimed covered. Competition idea:
  require rater_id fields and refuse equal ids, scored against
  breaking existing gold files that lack the field; run only if
  self-agreement is measured in practice, not by structure.

## Implemented

- modules/human_gold.py: _rater_map refuses duplicate ids and
  labels outside KINDS; agreement always returns shared/a_only/
  b_only coverage; pe == 1 returns cohens_kappa None.
- Tests: 1 new test covering all four shapes; normal two-class
  perfect agreement still returns kappa 1.0 (existing test).

## Measured after

Duplicate and invalid shapes raise ValueError; single-class
returns agreement 1.0, kappa None; tiny overlap returns
shared 1, a_only 99, b_only 0, kappa None. Labeled thought data:
shapes are same-family proxy constructions, human_gold=false;
usable for stopping inflated claims, never for raising proof.

## Decision

Ship. Next cycles still owe the owner-gated parent measurements
(new frozen human gold for extractor recall and judge agreement)
or a different hole; integrity sub-holes under either parent
remain capped by docs/107.
