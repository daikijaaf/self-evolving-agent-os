# Proxy label integrity (v1.116.0)

Cycle accounting: constant user (P00), via the proof gate that keeps
owner-proxy labels from becoming human evidence. Proof hole named:
validity of modules/proxy_labels.claim_allowed, the guard behind
"proxy never raises human_gold / real_chat_precision / link hit
rate / happiness / calibration" (docs/58-59; human gold 60 frozen,
proxy agreement 43.3%, extractor recall 0/48). Inventory units
added: 0. Owner minutes requested: 0 (no queue addition). Degrees
held: soul 81, vessel 90, proof 31. Update, not Evolution; gate
hardening is not phase-one progress (docs/87/88). No consultation
with another AI this cycle.

## Measured before

Run directly against claim_allowed / score_proxy: metric respellings
"Human_Gold", " human_gold " and "human-gold" with evidence_kind
"proxy" all returned allowed=True, routing around the forbidden
set by spelling alone. n=NaN, n=inf, n=True and n=0.5 all returned
allowed=True for human_gold (NaN compares False against n<=0).
score_proxy counted the same proxy row five times as n_proxy=5,
tp=5; an invalid proxy_label "bogus" scored as fp+fn instead of
being refused; duplicate queue ids silently last-won.
make_proxy_record accepted id "" and None with an empty labeler.
disagreement_resolution counted one card three times as n=3.

Falsifier pre-registered: any respelling or unmeasured n still
allowed, or duplicates still inflating n, means rollback.

## Dialectic and premise attack

- Thesis: callers pass canonical metric names and real counts.
  Antithesis: the same respelling hole already fell in inventory
  (docs/109), observer (docs/110), holdout (docs/111) and adoption
  (docs/112); a forbidden-claims set keyed on exact spelling is a
  list of spellings, not a guard. Synthesis: canonicalize metric
  and evidence identity (strip, casefold, hyphen/space to
  underscore) before the set lookup.
- Premise: n is a count, any positive number is evidence. Attack:
  NaN is what a failed upstream count produces, and it was
  "independent evidence present". Fate: fallen; only a positive
  non-bool int is measured evidence.
- Premise: duplicate rows are the caller's problem. Attack: proxy
  n is quoted as evidence volume (237+231 labels, docs/58); five
  copies of one row manufacturing tp=5 inflates exactly the number
  readers trust. Fate: fallen; identical duplicates count once,
  conflicting duplicates for one id raise instead of last-winning.
- Premise: this makes proxy evidence safe. Fate: fallen. A caller
  asserting evidence_kind="human_gold" is still believed; this
  function cannot authenticate provenance. That stays undecided
  and must be closed where authenticated labels are loaded, not
  claimed here. Synonym metrics ("gold_labels") also still evade;
  a metric registry stays undecided.

## Competition

Three candidate fixes: (1) canonicalize at every caller, (2) an
enum of metrics/evidence kinds, (3) guards inside proxy_labels.
(1) fell: no production caller enforces it. (2) fell for now: it
changes the API before the authenticated-label loader exists to
shape it. (3) won: smallest change, normal paths unchanged.

## Implemented

claim_allowed canonicalizes metric/evidence and requires positive
non-bool int n. score_proxy validates ids and kinds, dedupes
identical proxy/queue rows, raises on conflicting duplicates.
make_proxy_record requires non-blank id and named labeler.
disagreement_resolution dedupes identical cards, raises on
conflicts. All measured shapes above now refuse or count once;
existing tests unchanged and passing. Backtest: proxy_labels has
no caller outside its tests in-repo, so no recorded score changes;
labeled thought data is the shape table above.
