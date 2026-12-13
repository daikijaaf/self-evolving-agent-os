# Pre-work cycle governor (v1.98.0)

Cycle accounting: constant user (P00); proof hole closed one step:
docs/94 decided gate hardening is not a default cycle filler, but
`cycle_accounting` only labels a cycle detached after the work is
done, so the decision changed no future cycle by itself.
Inventory units added: 0. Owner minutes: 0 (no queue addition;
the constructed inventory unit stays pending, not re-asked).

## Dialectic and premise attack

- Thesis: recording detached cycles is enough; the share is now
  measured (docs/94). Antithesis: a label applied after spending
  the cycle cannot return the time; last-30 detached lower bound
  was 53.3% under exactly that recording regime. Synthesis: move
  the same rule before work.
- Premise 1: a pre-work block is just recording earlier. Attack:
  counterexample is the gate-hardening run itself, 16 commits
  each individually recorded and none stopped. Fate: fallen.
  Blocking changes which cycle runs; recording only describes it.
- Premise 2: naming a proof hole proves the cycle is accounted.
  Attack: a hole can be named in words and closed in none, the
  same same-family proxy weakness as docs/94 subjects. Fate:
  fallen as proof; survives as a necessary condition only. The
  governor never raises proof and never counts inventory.
- Premise 3: two detached cycles should stop everything. Attack:
  that would also stop the proof-hole cycle that ends the spin.
  Fate: fallen in blanket form; the stop exempts a proposal that
  names a proof hole (empty-spin rule, docs/93 class B governor).
- Competition idea recorded: governor vs supervisor-only review
  vs owner approval per cycle. Owner approval prices owner time
  as input and was rejected (docs/88); supervisor review is
  same-family and after the fact. Governor won as the only
  pre-work, reproducible option. External-family review of
  proposals stays unrun: external sending is a standing stop.

## Measured (anonymized aggregates, all history)

- Backtest over 129 commit subjects (proxy bounds, docs/94):
  gate-hardening detached 16 (12.4% lower bound; last 30:
  16/30 = 53.3%), problem 10, proof 31, unclassified
  unmeasured 72. Accounted upper bound 31.8%.
- Under the governor, a proposal with the gate-filler shape
  (constant named, no inventory unit, no proof hole) is blocked
  before work; the 16 historical gate commits are the measured
  class it would have stopped or forced to name a hole.
  Unclassified history neither blocks nor allows: unmeasured.
- Labeled thought data: labels are proxy (keyword, same-family),
  human_gold=false, usable for stopping detached cycles, never
  for raising proof or claiming inventory.

## Decision

`cycle_governor` in modules/inventory.py: block before work when
no constant, neither inventory unit nor proof hole, a queue
addition without why_owner, or two consecutive detached cycles
without a named proof hole. Soul 81 / vessel 90 / proof 31 held.
Update, not Evolution: unknown-task improvement unmeasured.
