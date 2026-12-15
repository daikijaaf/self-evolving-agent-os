# 143 Psych gate integrity (v1.146.0)

Constant: user P00 (a psychology gate that a respelling can
switch off spends owner trust and can time pressure at a tired
owner). Proof hole: dark-pattern / sensitive-variable refusal
and tighten-only proxy gate validity in modules/psych.py and
the starter chief copy (identical files). Measurement:
adversarial shape probes. Falsifier: any probe still allows a
dark pattern, stores a malformed state claim, or routes proxy
past a fatigue/overwhelm signal, or a normal-shape verdict
changes.

## Premise attack (measured 2026-12-15 15:29 JST cycle)

Premises attacked: (1) Exact spelling is identity — fallen:
check_intervention allowed "Guilt", fullwidth guilt,
"urgency pressure", "hidden-default", None and blank;
fullwidth/zero-width "delete" and Japanese 送信してください /
解約してください (no する suffix) read non-irreversible and
routed proxy under measured fatigue 0.9; fullwidth loss
framing and fullwidth/zero-width "owner is tired" passed.
(2) Present numbers are measurement — fallen: value True /
"0.8", confidence NaN / 5 / -1 / True, whitespace and
non-text signal, ts NaN (crashed current_state via SQLite
NULL) and far-future ts (immortal, age clamped at 0) were
stored; half_life 0 crashed, -1 gave confidence 1.8 and
uncertainty -0.8, NaN gave NaN confidence. (3) Registries
are fixed — fallen: FORBIDDEN_VARIABLES.discard("race")
succeeded. (4) Truthy urgent is owner intent — fallen:
urgent="no" switched the fatigue deferral and the reporter
hold off. (5) Owner correction wins forever — fallen as
stated: a 31-day-old owner correction (stale, confidence
0.0) blocked a fresh observed fatigue 0.95, so the gate read
stale and tightened nothing. Counterexample kept: normal
observe/correct/defer/loss-frame/premise shapes unchanged.
Semantic manipulation beyond spelling, and caller-asserted
source provenance, undecided: this is a tripwire, not proof
of intent. Competition: coerce / raise / safest verdict;
raise won for stored claims and intervention names, safest
(tighten) for gate inputs: only urgent=True is urgent, a
claimed-measured malformed value reads 1.0, unscannable
decision text routes owner.

## Fix

Both copies: one canonical identity (NFKC + format-char
strip + casefold + separator collapse) for domain, variable,
source and intervention names, forbidden names included;
canonical text for irreversible/loss/gain/psych-claim scans,
Japanese irreversible verbs without the する suffix; value
and confidence finite non-bool numbers in 0..1, signal
non-blank text, ts finite and not future; half-life and now
validated, malformed legacy rows read unmeasured, never
crash. Selection by decayed confidence, then owner rank,
then recency, so a fresh correction outranks inference and
a stale one releases. TAXONOMY read-only nested,
FORBIDDEN_* and SOURCES frozensets. Backtest: callers are
tests and the starter psych-* CLI (normal shapes: argparse
floats, store_true urgent), unchanged.

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured.
