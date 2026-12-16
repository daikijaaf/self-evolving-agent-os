# Credibility row-adapter shape integrity (v1.172.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: row-adapter shape validity of
modules/credibility.py (thought_from_row, label_state_from_rows,
psych_view, memory_view), the recorded docs/169 residual.
Inventory units added: 0 (no third-party application observed;
records are not inventory). Owner minutes: 0 requested, no queue
addition. Degrees held: soul 81, vessel 90, proof 31. Gate
hardening, not phase progress (docs/87/88). Update, not Evolution:
no unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 2 rounds under the unified chain; Muse fetched,
probed, verified each spec by execution, implemented and tested.
Round-1 spec failed verification: preserving int id contradicts
Item's visible-text id contract (normal SQLite id 1 reads "1"),
pinned string coercion contradicts the _row_bool refusal
precedent, memory_view returns a dict with no pinned key, psych
ts NaN already refused, and the named skills path does not exist.
Round-2 decided full adapter-family closure, int-id coercion and
exact-bool pinned, but invented field details (a content field,
label state keys, MemoryItem/Observation/Tier.core types in a
standalone duck-typed module); the verified subset below was
implemented against the actual API.

## Measured before

- thought_from_row id None/True/1.5/["a"]/{"a":1} became the
  phantom ids "None"/"True"/"1.5"/"['a']"/"{'a': 1}" via str();
  a missing id defaulted to "thought", making every id-less row
  the same thought; thought_weight on an id-None row scored
  0.683311. Non-dict rows raised AttributeError.
- label_state_from_rows: dict-as-rows and str rows raised
  TypeError, a row missing source raised KeyError, a None row
  raised TypeError; weight shapes already refused.
- psych_view: observation None raised AttributeError; ts "5"
  and ts True were accepted via float() as measured signals.
- memory_view: tier None/123 read as an unknown kind via
  str(tier), created_at "5"/True via float(), pinned="false"
  pinned via bool(), access_count -5/NaN silently read as 0,
  "3" raised TypeError, True counted as 1, and a missing
  attribute raised AttributeError.
- Not closed this cycle, recorded residuals: homoglyph and
  synonym identities stay distinct (undecided, as docs/168);
  direct attribute mutation of alpha/beta to inf is not guarded
  (record paths are); asserted provenance is unauthenticated.

## Premise attack

- Premise: str() coercion is a tolerant id boundary.
  Counterexample measured: it manufactures identities no ledger
  row had, and distinct malformed rows collide ("None" from
  None and from the literal string). Fate: fallen; int (SQLite)
  and visible text are the id shapes, the rest refuse.
- Premise: a default id is harmless convenience. Counterexample:
  every id-less row becomes one thought, so corroboration and
  outcome history attach to a shared phantom. Fate: fallen;
  missing id refuses.
- Premise: duck-typed adapters should coerce like Python
  (str/float/bool). Counterexample measured: bool("false")
  pins a memory forever against decay, float(True) timestamps
  a signal at 1. Fate: fallen; adapters share the module's
  finite/bool/visible-text guards.
- Premise: boundary error type does not matter. Counterexample:
  AttributeError/TypeError/KeyError leaks are indistinguishable
  from internal bugs to a caller catching ValueError refusals.
  Fate: fallen; malformed shapes refuse with ValueError.
- Premise: hardening the adapters raises proof. Fate: fallen;
  proof 31 held, detached gate hardening (docs/87/88).

## Change

thought_from_row requires a dict row with an id that is int
(non-bool, coerced to text as before) or visible text.
label_state_from_rows requires a sequence of dict rows each
carrying label and source. psych_view requires a dict
observation and a finite non-bool ts. memory_view requires the
duck-typed attributes, a visible-text tier (Tier enum value or
text), finite non-bool times, exact-bool pinned, and an int
access_count >= 0. Normal shapes are unchanged: SQLite int id,
label rows with capped weight, psych observation, MemoryItem
with Tier enum and access_count, pinned memory not decaying.

## Competition

Design A strict refusal vs design B coerce-with-audit flag vs
design C preserve int ids by widening Item: B fell on complexity
and silent pollution (commander round 1), C fell against the
visible-text identity contract shared by registry, derived_from
and superseded_by (docs/168/169); A won. Competition idea (not
run): adversarial Unicode fuzz harness over gate modules
(docs/162/163/167 residual, still open).

## Backtest

Labeled thought data is the measured shape table above; no
private data, anonymized aggregates only. Falsifier: any phantom
id accepted, missing id defaulted, label/psych/memory malformed
shape not raising ValueError, or a normal shape changing means
rollback; none did after the change. Full suites re-run in the
working tree (counts in CHANGELOG; working tree includes
untracked somatic work and a modified PILOT-METRICS.md not in
this commit).
