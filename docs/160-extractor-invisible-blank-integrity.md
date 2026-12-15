# Extractor invisible-blank integrity (v1.162.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: the frozen-gold scoring contract of
modules/declarative_extractor.py, at the intersection of docs/104
(blank gold line) and docs/106 (invisible-format duplicates).
Inventory units added: 0 (no third-party application observed;
records are not inventory). Owner minutes: 0 requested, no queue
addition. Degrees held: soul 81, vessel 90, proof 31. Gate
hardening is detached accumulation (docs/87/88), not phase
progress. Update, not Evolution: no unknown-task improvement was
independently measured.

## Measured before

- Gold-none row with line of only ZWSP, plus one risk row:
  n=2, exact 2/2, precision/recall 1.0. Same for BOM+word-joiner
  +space. The invisible row abstains by construction, so the
  point is guaranteed and measures no extraction (docs/104's
  blank argument, evaded by characters strip() does not remove).
- extract_declarative(None) read ("none", "declarative_empty"),
  a measured label for unmeasured input; 123/True/list crashed
  with AttributeError. extract(123, brain=...) handed non-text
  to the brain, which could claim a label for it.
- brain_id of only ZWSP passed the non-empty check: attribution
  to a name that renders as nothing. Gold id likewise.

## Premise attack

- Premise: strip()-blank is blank. Counterexample measured
  above. Fate: fallen; blankness is visible blankness.
- Premise: every Cf character is meaningless, so strip them
  everywhere. Counterargument: ZWNJ/ZWJ carry script/emoji
  semantics inside real text (docs/106 left merging undecided),
  and stripping Cf before cue matching would change scores on
  an already-frozen gold set without changing its hash.
  Fate: fallen as stated; survives only for blankness, where a
  Cf with no base character joins and breaks nothing.
- Premise: None is empty text. Counterexample: None is missing
  input, and "none" is a label in KINDS; conflating them mints
  a measured none. Fate: fallen; non-text raises, blank text
  keeps declarative_empty.
- Premise: hardening the harness raises proof. Fate: fallen,
  proof 31 held; the real extractor hole (0/48) still closes
  only on new frozen human gold, unmeasured here.

Competition: coerce non-text to "" / safest verdict "none" /
raise. Raise won for non-text (unmeasured must not read as a
label); safest established verdict kept for blank text.

## Labeled thought data (input -> required label)

- gold line ZWSP-only / BOM+WJ+space / ZWNJ-only / ZWJ-only /
  soft-hyphen-only, gold none or risk -> refuse
- gold line with visible content plus Cf -> score normally
- gold id / brain_id format-characters-only -> refuse
- extract_declarative(None/123/True/list/bytes) -> refuse
- extract(non-text, brain) -> refuse before the brain is called
- extract_declarative(ZWSP-only) -> ("none", "declarative_empty")
- Cf-split cue ("ris<ZWSP>k of delay") -> abstain, recorded limit

## Change

modules/declarative_extractor.py: one _visible() helper (removes
Unicode Cf) decides blankness for gold lines, gold ids, brain_id
and declarative_empty; cue matching still sees the original text.
Non-text input raises ValueError in extract_declarative and
extract. Backtest: synthetic frozen set still scores n=28 with
the same hash (test suite), normal shapes unchanged, full module
suite 611 tests pass (includes the untracked somatic test, not
committed). Falsifier: any probe above still scores/claims, or a
normal shape changes, rolls this back.

No other AI was consulted this cycle; gap selection, probes, fix
and docs are Muse's own under the scheduled task.
