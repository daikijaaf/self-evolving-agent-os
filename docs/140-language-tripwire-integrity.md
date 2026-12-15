# 140 Language-tripwire integrity (v1.143.0)

Constant: user P00 (a missed negation inverts an instruction;
a clean register verdict on unmeasured text spends owner
trust). Proof hole: language tripwire validity, different
parent from dimension frame (docs/139). Measurement:
adversarial shape probes against modules/language.py.
Falsifier: any probe still reads clean/no-negation, or a
normal-shape verdict changes.

## Premise attack (measured 2026-12-15 12:29 JST cycle)

Premises attacked: (1) Exact lang/target spelling is the
identity — fallen: lang="JA", " ja ", fullwidth and
zero-width spellings made has_negation return False on a
negated Japanese sentence and register_check return []
(clean) on plain-form business Japanese; target="Business"
and "KEIGO" likewise switched checks off. (2) Unknown or
blank reads safe — fallen: lang="xx" read no-negation and
clean; blank text detected as ("en", 0.3), a language claim
with no evidence; register_check("") was clean; non-text
crashed detect/register but has_negation(None) read False.
(3) Registries fixed — fallen: clearing NEGATION["ja"] or
TUNISIAN_MARKERS erased negation and dialect flags.
(4) Substring cues are negation — fallen both ways:
fullwidth "Ｄｏ ｎｏｔ" and zero-width "h\u200bey" /
"だ\u200b。" evaded, while "whenever" matched "never".
Counterexample kept: normal ja/en/ar/fr/es verdicts and
Tunisian marker detection unchanged. Semantic quality
survives undecided: this is a surface tripwire, not
understanding; paraphrase and dialect semantics unmeasured.
Competition: raise-on-unknown vs safest verdict; safest won
for unknown language (negation True, register flagged),
raise won for blank/non-text (unmeasured is not clean).

## Fix

One _canon (NFKC + format-strip + casefold) for lang/target
identity; text normalized the same way before matching;
blank detect returns ("und", 0.0, "no-text-unmeasured"),
blank has_negation/register raise ValueError, non-text
raises TypeError; unknown language takes safest verdict;
NEGATION is a mapping proxy of tuples, TUNISIAN_MARKERS a
tuple, stopwords frozensets; Latin negation cues require
letter boundaries. Backtest: callers are tests only
(test_language, test_human_dimensions), normal shapes
unchanged; 536 module tests pass (532 + 4 regression).

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured.
