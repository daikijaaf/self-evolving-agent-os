# Detached share backtest (v1.97.0)

Cycle accounting: constant user (P00); proof hole closed one step:
detached share of accumulation was asserted (docs/87/88) but never
measured over history. Inventory units added: 0. Owner minutes: 0
(no queue addition; unit confirmation stays pending, not re-asked).

## Dialectic and premise attack

- Thesis: the ledger (docs/92) can now classify applications, so
  accumulation is measured. Antithesis: a ledger with zero entries
  measures nothing about the 128 commits already accumulated.
  Synthesis: backtest the history itself, but only as bounds.
- Premise 1: commit subject = intent. Attack: subjects are written
  by the measured family and can mention proof while closing no
  hole (counterexample: gate commits carrying "proof held").
  Fate: fallen as point claim; survives only as bounds, gate
  subjects counted detached even when proof is mentioned.
- Premise 2: unclassified commits are detached. Attack: absence of
  a keyword is absence of evidence (docs/91: unobserved =
  unmeasured). Fate: fallen; unclassified stays unmeasured.
- Premise 3: an LLM judge would classify better. Attack: same
  family, circular, costlier, unauditable. Fate: fallen for now;
  keyword bounds are reproducible by any third party, which is
  itself closer to the inventory unit than a smarter judge.
- Competition idea recorded: frozen keyword classifier vs blind
  external-family labeling of the same 128 subjects; disagreement
  rate would price the proxy. Not run: external sending is a
  standing stop, so it waits for an approved channel.

## Measured (anonymized aggregates, all history)

- 128 commits: gate-hardening detached 16, problem statement 10,
  proof measurement 30, unclassified unmeasured 72.
- Detached share lower bound 12.5% full history; accounted share
  upper bound 31.25%. Inventory units 0; proof 31 held.
- Recent window is worse: last 30 commits, detached lower bound
  53.3% (16/30), accounted upper bound 23.3%. The gate-hardening
  run, not early work, is the detached accumulation docs/87 named.
- Labeled thought data: labels are proxy (keyword, same-family),
  human_gold=false, usable for stopping detached cycles, never
  for raising proof or claiming inventory.

## Decision

Gate hardening stops being a default cycle filler: a cycle whose
only output is another gate predicate must name the inventory unit
or proof hole it closes, else it is recorded detached at commit
time by cycle_accounting. Soul 81 / vessel 90 / proof 31 held.
Update, not Evolution: unknown-task improvement unmeasured.
