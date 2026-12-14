# Premise gate integrity (v1.119.0)

Cycle accounting: constant user (P00), via the proof gate on the
standalone premise gate, the tripwire that enforces standing
premises (no spending, user first) on text. Proof hole named:
validity of modules/premise_gate.py, a different parent from the
opinion gates (docs/115) and credibility (docs/114). Inventory
units added: 0. Owner minutes requested: 0 (no queue addition).
Degrees held: soul 81, vessel 90, proof 31. Update, not
Evolution; gate hardening is not phase-one progress (docs/87/88).
No consultation with another AI this cycle.

## Measured before

Run directly against the module. severity="Reject", "REJECT",
" reject ", "block", "", None and True all returned verdict
"flag" on a hit, and assert_passes("wire the money") did not
raise: a capitalization typo silently downgraded a reject premise
to a flag. violation_phrases=[""] and [" "] rejected every text
(empty pattern matches everywhere); [None] and [123] raised
TypeError at check time; a bare string "wire the money" iterated
per character and rejected "hello world" on single letters.
Empty key/statement produced unattributable hits; duplicate keys
were accepted. Matching was literal: "wire\tthe\nmoney", NBSP,
zero-width and fullwidth spellings all passed, so any phrase
crossing a line break in a real document evaded the gate.

Falsifier pre-registered: any severity spelling still downgrading
reject, any malformed config matching/crashing at check time, or
any whitespace/format variant still passing means rollback.

## Dialectic and premise attack

- Thesis: severity is authored once, exact spelling is fine.
  Antithesis: config is hand-written and copied between projects
  (the module advertises copy-paste use); one capital letter
  inverted the strongest verdict into the weakest, the respelling
  hole of docs/109-115 at the verdict layer. Synthesis: severity
  canonicalizes strip+casefold, unknown fails closed to "reject".
- Premise: malformed config should fail at check time or match
  everything (fail closed). Attack: blank phrase rejecting all
  text destroys the gate's signal and trains operators to remove
  it; TypeError at check time invites a caller-side pass. Fate:
  fallen; config errors raise at construction, where the author
  is present. A bare string is one phrase, the evident intent.
- Premise: literal substring matching is the documented tripwire
  limit (paraphrase evades). Attack: a newline inside a phrase is
  not paraphrase, it is ordinary document formatting, and NBSP /
  fullwidth / zero-width are respellings, not semantics. Fate:
  fallen for formatting variants (NFKC, format-char strip, \s+);
  paraphrase evasion survives as the stated limit, undecided
  beyond a different-family judge.
- Premise: this makes premise enforcement trustworthy. Fate:
  fallen. Substring hits still fire inside longer words, negation
  handling is adjacent-only, and no caller outside tests/example
  exists in-repo, so field effect is unmeasured; proof 31 held.

## Competition

Three candidate fixes: (1) raise on unknown severity, (2) clamp
unknown severity to "flag" (the default), (3) fail closed to
"reject" with canonicalization. (2) fell: it is the measured bug.
(1) fell: premises loaded from config at runtime would crash the
gate and invite a caller-side skip; construction-time raise is
kept only for structurally malformed config (blank phrases, empty
key), where no verdict exists to fail closed to. (3) won.

## Implemented

Premise.__post_init__ canonicalizes key/statement/severity,
unknown severity becomes "reject", phrases must be a non-empty
list (or one bare string) of non-empty strings; PremiseGate
rejects duplicate canonical keys and precompiles patterns over
NFKC/format-stripped text with phrase whitespace as \s+. All
measured shapes now reject, raise at construction, or hit;
existing tests and the steal-in-10-minutes example unchanged.
Backtest: premise_gate callers in-repo are tests and the example
only, both pass unchanged; labeled thought data is the shape
table above.
