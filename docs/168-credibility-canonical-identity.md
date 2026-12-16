# Credibility canonical identity (v1.170.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: identity validity of modules/credibility.py, the
one-score engine retrieval, label state, prediction confidence,
decision gate and cost tier derive from (docs/114 hardened finite
numbers, docs/153 future evidence; registry/label identity was
exact-spelling). Inventory units added: 0 (no third-party
application observed; records are not inventory). Owner minutes:
0 requested, no queue addition. Degrees held: soul 81, vessel 90,
proof 31. Gate hardening, not phase progress (docs/87/88). Update,
not Evolution: no unknown-task improvement was independently
measured. Consultation: Claude (claude-opus-4-5-20251101, Anthropic
API) commanded in 2 rounds under the unified chain; Muse fetched,
probed, verified each spec by execution, implemented and tested.
Round-1 spec failed verification: it named nonexistent
SourceRegistry/LabeledThought classes, a dict-shaped label_state,
skills/SKILL.md, and a third canon form conflicting with docs/131.
Round-2 aligned the canon and registry-key strategy, but its
falsifiers still assumed silent duplicate deduplication and
attribute-style returns, and it excluded the fail-open
reversibility shape on a wrong rationale; those parts were not
executed as written. The verified subset below was implemented.

## Measured before

- label_state split one label by spelling: Yes / "yes " / YES from
  three independent sources read support 0.5736 three ways, state
  contested, margin 0.0. The same label respelled could not settle.
- Registry identity split: add_source("Wire", official) and
  add_source("wire ", web) both registered; Item(source_id="wire")
  resolved to the unregistered unknown prior, source_trust 0.5,
  not the official 0.8. Duplicate canonical item ids "Fact" /
  "fact " both registered.
- Invisible identities passed: Source(ZWSP, owner) and Item(ZWSP)
  accepted (strip does not remove format characters); a ZWSP-only
  label read provisional. An int label mixed with str raised
  TypeError mid-sort, not a boundary refusal.
- decision_threshold("high", {}) returned 0.75: a reversibility
  dict without "score" (likewise "") silently defaulted to 0.0 and
  lowered the threshold, routing decision_gate(0.76, high,
  {"tier": "x"}) to proxy. Missing measurement failed open.
- Not closed this cycle, recorded residuals: Source(alpha=1e308,
  beta=1e308).trust collapses to 0.0 (overflow); dict-shaped
  corroborations raise AttributeError; thought_from_row id None
  becomes "None"; superseded_by=123 applies the cap; homoglyph
  and synonym identities stay distinct (undecided, as docs/163).

## Premise attack

- Premise: independence_key canonicalization (docs/114) already
  made identity canonical. Counterexample measured: corroboration
  grouping was canonical, but registry keys, origin lookup, item
  lookup and label aggregation were exact-spelling, so the origin
  itself was missed under a respelling. Fate: fallen; identity
  must be canonical at every boundary, not one grouping step.
- Premise: a new whitespace-collapsing canon is cleaner.
  Counterexample: docs/131/162/163 already fixed identity forms;
  a third form makes cross-module identity disagree. Fate:
  fallen; credibility adopts the docs/131 form exactly (NFKC +
  format-char strip + strip + casefold). Internal spacing stays
  significant here, unlike thought_ledger labels (docs/162);
  recorded, not silently unified.
- Premise: canonicalizing ids at construction is simplest.
  Counterexample: score/pointer/sweep echo display ids; mutating
  them breaks round-trip for no correctness gain. Fate: fallen;
  registry keys and lookups canonicalize, display ids preserved,
  sweep returns original ids.
- Premise: first-seen original label form should be returned.
  Counterexample: return value then depends on vote order, so two
  runs of the same evidence disagree. Fate: fallen; canonical
  label and support keys returned, deterministic.
- Premise: missing reversibility score is a harmless default.
  Counterexample measured: it lowered the high-stakes threshold
  and routed proxy. Fate: fallen; dict without score and
  non-numeric shapes refuse, only explicit None means no
  adjustment.
- Premise: asserted source kind/id is authenticated provenance.
  Fate: believed, undecided, not claimed closed (as docs/167).
  Canonical identity stops respelling splits, not forgery.

## Change

_canon upgraded to the docs/131 form. Source/Item ids must have
canonical (visible) content. CredibilityEngine registry keys are
canonical with duplicate-canonical refusal; _item, _resolve_source
(exact key, then canonical match over raw external dict keys),
record_outcome/record_correction source update, derivation cycle
check and _as_score item lookup all resolve canonically.
label_state aggregates on the canonical label, refuses invisible
or non-text labels, returns canonical label/support keys.
decision_threshold refuses a reversibility dict without "score"
and non-numeric reversibility; None and dict-with-score unchanged.

## Competition

Design A construction-time canonicalization vs design B
registry-key/lookup canonicalization vs design C alias registry:
A fell (display-id echo breakage), C fell on complexity (new state
to corrupt), B won, smallest change closing every measured split.
Competition idea (not run): adversarial Unicode fuzz harness over
gate modules (docs/162/163/167 residual, still open).

## Backtest

Labeled thought data is the measured shape table above; no private
data, anonymized aggregates only. Falsifier: any respelled label
splitting support, respelled origin missing its registered prior,
invisible id/label accepted, or score-less reversibility lowering
a threshold instead of ValueError means rollback; none did after
the change (label settles at support 0.854, origin trust 0.8).
Normal shapes verified: lowercase ids, x/y labels, sweep original
ids, reversibility None 0.75 and {"score": 0.8} 0.87 at high
stakes. Full suites re-run in the working tree (counts in
CHANGELOG; working tree includes untracked somatic work not in
this commit).
