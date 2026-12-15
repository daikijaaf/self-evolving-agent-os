# 142 Holdout leakage integrity (v1.145.0)

Constant: user P00 (a leaked holdout manufactures proof and
spends owner trust on a false Evolution claim). Proof hole:
holdout split / one-time confirmation validity in
modules/holdout_discipline.py and the starter crucible copy,
second layer on docs/111 (same parent, new shapes, as
premise_gate docs/116 -> docs/137). Measurement: adversarial
shape probes. Falsifier: any probe still reads disjoint,
registers a second claim, or confirms twice / on NaN, or a
normal-shape verdict changes.

## Premise attack (measured 2026-12-15 14:29 JST cycle)

Premises attacked: (1) Ids arrive as a collection — fallen:
validate_split("h1", ["h1"]) read ok (bare string iterated per
character, tuning={h,1}); register("c", "h1") froze {h,1} and
confirm(["h", "1"]) matched. (2) Strip+casefold is identity —
fallen: zero-width, fullwidth and decomposed spellings of the
same id read disjoint; a zero-width claim key bought a second
registration. (3) str() coercion is harmless — fallen: None and
True became ids "None"/"True", 1.0 vs 1 read disjoint.
(4) Present result means measured — fallen: {"f1": nan}
confirmed and consumed the one shot. (5) Registry state is
the gate's — fallen: reg.claims[key]["confirmed"] = False
reset the one confirmation and re-confirmed at a better
score. Counterexample kept: normal splits, corrections,
int ids (1 vs "1" overlap) and confirm-once unchanged;
holdout id case still preserved ("H1" vs "h1" distinct by
design). Alias/paraphrase ids and caller-asserted provenance
undecided: identity is spelling, not semantics. Competition:
coerce / raise / safest verdict; raise won for malformed
collections and ids, safest (not-ok) inside validate_split,
refuse-without-consuming for non-finite results.

## Fix

Both copies: ids must be a collection of str/int (bare
string/bytes/dict/None and bool/float/None ids refused);
id and claim identity NFKC + format-char strip (claim also
casefold, text only); p-values refuse bare string/dict;
n_tests and seed are integers; a result with a NaN/inf/
blank/None leaf is not present and does not consume the
confirmation. ClaimRegistry state is private; claims
returns a deep copy. Backtest: callers are tests, the
steal-in-10-minutes example and benchmark no_signal_worlds,
all normal shapes unchanged; frozen hashes for normal ids
unchanged.

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured.
