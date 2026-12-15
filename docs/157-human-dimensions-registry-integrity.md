# Human-dimensions registry integrity (v1.159.0)

Constant served: user (P00). modules/human_dimensions.py carries the
non-inference contract (dimensions apply to a person only as
self-declared) plus the language/country/kind measurement surface.
Proof hole closed: respelled identity switched classification off,
unmeasured input read as a measured "none", and the registries
themselves were rewritable in-process. Gate hardening, recorded as
detached accumulation under docs/87/88, not phase-one progress.
Inventory increment: none claimed. Owner-time cost: zero; no queue
addition. Soul 81 / vessel 90 / proof 31 held. Update, not Evolution
(no unknown-task improvement measured).

## Measured before (2026-12-16 probe, this cycle)

- `classify_kind("確認してください", "JA")`, fullwidth and zero-width
  language spellings all returned ("none", 0.4): the action marker
  was present, the check was off. Unknown language "xx" also read
  ("none", 0.4), and None/blank text read the same measured none.
- `country(" japan ")` and fullwidth spelling returned None (known
  country read unknown); `country(None)` crashed AttributeError.
- `gap_candidates("klingon")` iterated per character and returned
  ['g','i','k','l','n','o']; [None, 123, ""] became gap candidates
  'None'/'123'/''; " en " was a gap while "en" is known.
- Registries mutable: `LANGS.clear()` moved counts languages 10 -> 0;
  DIMENSIONS (the self-declared-only contract) and KIND_MARKERS were
  rewritable by any in-process caller.

## Premise attack

1. "Exact spelling is the identity." Fallen, same class as
   docs/140/150: one upstream case/width difference silently
   disabled classification or manufactured gaps. Counterexample:
   "JA" vs "ja" above.
2. "Unknown/blank safely reads none." Fallen: ("none", 0.4) is a
   measured verdict with a confidence, indistinguishable from a
   real no-marker result; unmeasured must say so.
3. "Registries are constants by convention." Fallen: LANGS.clear()
   and a DIMENSIONS rewrite both succeeded; the non-inference
   contract rested on nobody touching the dict.
4. "Hardening raises proof." Fallen: no unknown-task, calibration,
   or field measurement changed; proof 31 held, detached cap
   applies. Semantic quality of markers/registry content stays
   undecided (shape/identity only).

Competition: coerce-and-continue (lowercase only, blank -> none)
vs raise vs safest verdict. Raise won for unmeasured shapes,
matching docs/140/156; canonical identity for respellings, since
the language/country meant is not in doubt. Country unknown
("Atlantis" -> None) survived: that is a measured lookup miss,
not unmeasured input.

## Labeled thought data (input -> required label)

- classify_kind(action text, "JA"/fullwidth/zero-width) -> action
- classify_kind(None/blank, "ja") -> refuse (never measured none)
- classify_kind(text, "xx") -> refuse (unknown language unmeasured)
- country(" japan ") -> Japan; country("Atlantis") -> None
- gap_candidates("klingon") -> refuse (a string is not a label set)
- gap_candidates(["JA"," en ","Klingon","klingon"]) -> ["Klingon"]
- LANGS.clear() / DIMENSIONS rewrite -> refuse

## Change

`modules/human_dimensions.py`: one `_canon` (NFKC + format-strip +
casefold) for language/country/label identity; text normalized the
same way with spaces preserved (markers like "watch " keep their
word boundary); blank/non-text/unknown-language raise; bare-string
or malformed observed labels raise, gap output deduped by canonical
identity; all registries recursively frozen (MappingProxy/tuple).
Also reconciles VERSION/CHANGELOG, which still read 1.146.0 while
commits claimed v1.158.0 (recorded unreconciled in the 01:29 cycle):
VERSION is now 1.159.0 and CHANGELOG carries the missing
1.147.0-1.158.0 entries reconstructed from commit subjects/docs.

Backtest: normal shapes unchanged (counts 10/6/173/25/18/13/8,
template classification all languages/kinds, dataset generator
292 rows, template accuracy ceiling 1.0; full module suite).
Callers: tests + starter/eval/human_dimensions_dataset.py (grep
measured). Falsifier: any probe above still claims, or a normal
shape changes, rolls this back.
