# Falsifiable proof hole (v1.99.0)

Cycle accounting: constant user (P00); proof hole: the docs/95
governor accepted any truthy string as a proof hole, so naming
alone accounted a cycle and exempted it from the empty-spin stop,
the exact proxy weakness docs/95 premise 2 named but did not close.
Measurement: allow/block on four loophole shapes before/after.
Falsifier: any loophole shape still allowed means rollback.
Inventory units added: 0. Owner minutes: 0 (no queue addition).

## Dialectic and premise attack

- Thesis: naming a hole before work is enough discipline.
  Antithesis: measured before this change, `proof_hole: "x"`,
  `inventory_units: -5`, `inventory_units: "yes"`, and a repeated
  hole name after two detached cycles all returned allow.
  Synthesis: a hole claim must carry how it is measured and what
  result would falsify or stop the cycle; a count must be a count.
- Premise 1: a length or keyword threshold separates real holes
  from filler. Attack: "same hole forever" is long, grammatical,
  and closes nothing; thresholds reward wording, the same-family
  proxy again. Fate: fallen.
- Premise 2: measurement plus falsifier fields prove closure.
  Attack: both fields are still same-family text; a cycle can
  state them and never measure. Fate: fallen as proof; survives
  as a pre-registered commitment a later audit can check against
  outcomes. Post-cycle closure audit stays undecided, next hole.
- Premise 3: truthy inventory units are observed inventory.
  Attack: -5, "yes", and True all accounted; and even a positive
  count claimed pre-work is a prediction, not the observed
  third-party application docs/92 requires. Fate: fallen for
  non-counts (now blocked); positive pre-work counts survive only
  as proposals, never as inventory evidence.
- Competition idea recorded: wording threshold vs structured
  measurement/falsifier vs post-cycle closure audit only.
  Threshold fell above; audit-only repeats the docs/94 failure
  (label after spending). Structured fields won; audit is the
  undecided complement, not a substitute. External-family review
  of proposals stays unrun: external sending is a standing stop.

## Measured (anonymized aggregates, all history)

- Loophole shapes: 4/4 allowed before, 4/4 blocked after;
  this cycle's own proposal (hole + measurement + falsifier)
  allowed. Tests: 417 module tests pass.
- Backtest over 130 commit subjects (proxy bounds, docs/94):
  gate-hardening detached 16 (12.3% lower bound), problem 10,
  proof 31, unclassified unmeasured 73; accounted upper bound
  31.5%. Historical proposals carry no measurement/falsifier
  fields in subjects, so their falsifiability is unmeasured,
  never retroactively claimed.
- Labeled thought data: labels are proxy (same-family),
  human_gold=false, usable for stopping detached cycles, never
  for raising proof or claiming inventory.

## Decision

`cycle_accounting` in modules/inventory.py: a proof-hole claim
without proof_measurement and proof_falsifier is detached, and
inventory_units must be a non-negative integer count (bool
excluded). The governor's empty-spin exemption therefore only
applies to a falsifiable hole. Soul 81 / vessel 90 / proof 31
held. Update, not Evolution: unknown-task improvement unmeasured.
