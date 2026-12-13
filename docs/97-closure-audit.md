# Post-cycle closure audit (v1.100.0)

Cycle accounting: constant user (P00); proof hole: docs/96 made a
hole claim carry measurement and falsifier, but nothing checked
afterwards, so one commitment could be repeated forever.
Measurement: identical proposal after two detached cycles,
allow/block before/after; closure shapes missing/closed/falsified.
Falsifier: identical unclosed repeat still allowed means rollback.
Inventory units added: 0. Owner minutes: 0 (no queue addition).

## Dialectic and premise attack

- Thesis: pre-registration (docs/96) is enough discipline.
  Antithesis: measured before this change, the identical proposal
  ("same hole forever" + measurement + falsifier) returned allow
  3/3 after two detached cycles, with no outcome ever reported.
  Synthesis: audit closure after the cycle and make an unclosed
  commitment non-repeatable.
- Premise 1: self-reported closure proves the hole closed.
  Attack: same family reports its own measurement, the docs/94
  proxy weakness again. Fate: fallen as proof; survives as a
  visible commitment state. Closure never raises proof, never
  counts inventory; external audit stays the undecided complement
  (external sending is a standing stop).
- Premise 2: missing outcome means the cycle failed. Attack:
  unobserved is unmeasured, never zero or failure (docs/91).
  Fate: fallen; missing result or falsifier flag is
  unclosed_unmeasured, a distinct state from falsified.
- Premise 3: a falsified hole should be banned outright. Attack:
  falsification is information; retry under a changed measurement
  or falsifier is a new commitment, not repetition. Fate: fallen
  in blanket form; only the identical commitment is blocked.
- Competition idea recorded: closure audit vs owner sign-off per
  cycle vs external-family audit. Owner sign-off prices owner
  time as input (docs/88, rejected); external audit is stronger
  but unrun under the sending stop. Audit won as the runnable
  now option, explicitly weaker.

## Measured (anonymized aggregates, all history)

- Identical unclosed repeat: allowed before, blocked after;
  closed repeat allowed; falsified identical repeat blocked,
  falsified with changed measurement allowed. Missing-outcome
  shapes 5/5 unclosed_unmeasured, never closed. Tests: 422
  module tests pass.
- Backtest over 131 commit subjects (proxy bounds, docs/94):
  gate-hardening detached 16 (12.2% lower bound), problem 10,
  proof 32, unclassified unmeasured 73; accounted upper bound
  32.1%. Historical cycles carry no closure outcomes in subjects,
  so their closure is unmeasured, never retroactively claimed.
- Labeled thought data: labels are proxy (same-family),
  human_gold=false, usable for stopping detached cycles, never
  for raising proof or claiming inventory.

## Decision

`closure_audit` in modules/inventory.py: closed / falsified /
unclosed_unmeasured / not_auditable against the pre-registered
measurement and falsifier. `cycle_governor` blocks repeating a
hole whose last audit is unclosed, or falsified under the
identical commitment. Soul 81 / vessel 90 / proof 31 held.
Update, not Evolution: unknown-task improvement unmeasured.
