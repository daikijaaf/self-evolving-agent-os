# Credibility overflow and evidence-shape integrity (v1.171.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: finite-overflow and evidence-shape validity of
modules/credibility.py, the one-score engine (docs/114 finite
numbers, docs/153 future evidence, docs/168 canonical identity;
recorded residuals from docs/168). Inventory units added: 0 (no
third-party application observed; records are not inventory).
Owner minutes: 0 requested, no queue addition. Degrees held:
soul 81, vessel 90, proof 31. Gate hardening, not phase progress
(docs/87/88). Update, not Evolution: no unknown-task improvement
was independently measured. Consultation: Claude
(claude-opus-4-5-20251101, Anthropic API) commanded in 2 rounds
under the unified chain; Muse fetched, probed, verified each
spec by execution, implemented and tested. Round-1 spec failed
verification: it re-added _finite checks that already existed,
did not fix the outcome-weight overflow, declared outcomes=None
a normal shape without normalization, and claimed no skill-sync
was needed for a code commit. Round-2 chose stable scaling but
invented a Contradiction type and contradictions field (the
module has Correction/corrections), wrong Outcome/Corroboration
signatures, Item() without id, a float-returning credibility(),
and refusal of superseded_by="" which is the legitimate default;
its skill direction named a nonexistent skills/credibility-scoring.
The verified subset below was implemented.

## Measured before

- Source(alpha=1e308, beta=1e308).trust read 0.0, trust_at(0) 0.0,
  evidence_n 0.0, _prior_strength inf: finite pseudo-counts, sum
  overflowed, equal evidence read as no trust.
- credibility with Outcome(1, weight=1e308) and Outcome(0,
  weight=1e308) read score 1.0, band established, component
  outcome_accuracy nan, outcome_n inf: contradictory evidence
  failed open to maximum.
- Dict-shaped corroborations/outcomes/corrections, corroborations
  as a string, and label_state(["yes"]) raised AttributeError,
  not a boundary refusal; the same applied to dicts appended to
  the mutable evidence lists after construction.
- Item(superseded_by=123) and superseded_by=ZWSP applied the
  superseded cap; derived_from=[123, None] and [ZWSP] passed
  construction; Corroboration(123/ZWSP) passed construction and
  exploded at score; Item(source_id=123) exploded at score,
  source_id=None silently read the unknown prior.
- Not closed this cycle, recorded residuals: thought_from_row
  id None becomes "None" and id 123 becomes "123" (deferred by
  commander); homoglyph and synonym identities stay distinct
  (undecided, as docs/168); direct attribute mutation of
  alpha/beta to inf is not guarded (record paths are).

## Premise attack

- Premise: _finite inputs make arithmetic safe. Counterexample
  measured: every input finite, sums overflowed to inf/nan and
  score read 1.0. Fate: fallen; ratios and weighted means must
  be computed scale-stably, not by raw sums.
- Premise: refuse huge finite pseudo-counts/weights at the
  boundary. Counterexample: Beta(1e308, 1e308) is mathematically
  0.5 and aggregated weights can legitimately be huge; refusal
  breaks finite inputs and needs an unjustified cap. Fate:
  fallen for computation (stable scaling wins); survived only
  for stored state, where record_outcome refuses before mutating
  if alpha/beta would become inf.
- Premise: construction-time evidence validation suffices.
  Counterexample measured: lists are mutable; appending a dict
  after construction raised AttributeError in credibility().
  Fate: fallen; validate at construction and at consumption.
- Premise: empty superseded_by is invalid identity.
  Counterexample: "" is the dataclass default meaning not
  superseded, likewise source_id="" means unknown prior. Fate:
  fallen; ""/None mean absent, non-empty must be visible text.
- Premise: asserted source kind/id is authenticated provenance.
  Fate: believed, undecided, not claimed closed (as docs/167/168).

## Change

_beta_mean scales by max(alpha, beta); trust and trust_at use
scaled sums; evidence_n is delta-form. record_outcome and
record_correction refuse atomically before storing inf.
Outcome aggregation scales weights by the max weight, prior
pseudo-counts scaling with them, so accuracy and saturation are
mathematically unchanged; outcome_n reports a finite floor
instead of inf when the raw sum overflows. _evidence_list
validates corroborations/outcomes/corrections element types at
Item construction (None normalizes to []) and again at
credibility() entry; label_state refuses non-dict votes.
source_id, superseded_by, derived_from elements and
Corroboration.source_id require visible text under the docs/168
canon, with ""/None meaning absent where that is the default.

## Competition

Design A refusal caps vs design B stable scaling vs design C
rescaling stored alpha/beta on overflow: A fell (breaks finite
inputs, cap unjustified), C fell on complexity (stored state
rewritten silently), B won for computation with atomic refusal
only where stored state would become inf. Competition idea
(not run): adversarial Unicode fuzz harness over gate modules
(docs/162/163/167 residual, still open).

## Backtest

Labeled thought data is the measured shape table above; no
private data, anonymized aggregates only. Falsifier: huge equal
pseudo-counts not reading trust 0.5, contradictory huge outcomes
not reading accuracy 0.5, dict evidence not raising ValueError,
invisible superseded_by/parent/corroboration source accepted,
or record overflow mutating state means rollback; none did
after the change (contradictory huge outcomes score 0.5736,
provisional). Normal shapes verified: owner prior 0.9, normal
outcome accuracy 0.5, empty/None identity defaults, derived
parents list. Full suites re-run in the working tree (counts in
CHANGELOG; working tree includes untracked somatic work and a
modified PILOT-METRICS.md not in this commit).
