# Proof sprint / micro-cycle integrity (v1.127.0)

Constant served: user (P00). Proof hole named: the proof gate
itself (proof_sprint + proof_micro) that decides whether a
component score may move the proof degree. Classification:
Update, not Evolution; gate hardening is detached accumulation
(docs/87/88), not phase-one progress. Inventory increment: none
observed. Owner time this cycle: 0 minutes; no queue addition.

## Premise attack
- Premise: proxy evidence cannot raise human components.
  Counterexample measured 2026-12-14: proxy_guard allowed proxy
  evidence for "Human_Gold", " human_gold", "human-gold",
  "REAL_CHAT" and "Calibration" (5/5 respellings), because
  identity was exact-spelling. Fate: fallen.
- Premise: the $50 sprint cap is a hard cap. Counterexample:
  SprintLedger(cap=NaN).spend(1e9) allowed; spend(NaN) poisoned
  the book; spend(-1000) manufactured headroom; spend(True)
  counted as $1. Fate: fallen.
- Premise: a micro cycle's evidence delta counts measurements.
  Counterexample: a job returning None gave evidence_delta=1,
  gate_pass and claim=True with degree 35; blank hole name,
  budget_s=True and max_inflight=10000 were accepted; score=NaN
  crashed the cycle instead of recording a failure; score=True
  claimed. Fate: fallen.
- Premise: external waits park. Counterexample:
  choose_tier(0.1, " Human_Labeled ") returned tier 1; negative
  p95 returned tier 1. Fate: fallen.
- Premise: hardening this gate raises proof. Counter: no new
  human labels, outcomes or unknown-task results exist; the
  degree inputs are unchanged. Fate: fallen; proof 31 held.
  Synonym evidence kinds (e.g. "human labels") remain unmapped:
  undecided, they fail closed for human components.

## Fix
Canonical identity (NFKC, format chars removed, casefold,
separator runs folded to _) for components and evidence kinds;
unknown component / blank evidence fail closed in proxy_guard.
Finite non-bool guards: ledger cap/spend (negative refused),
run_parallel inflight 1..50 and time budget, degree scores
(duplicate canonical components refused). MicroCycle: named
hole, known component, tier budget (bool refused), inflight
1..50, revalidation of mutated attributes at run; None results
are not evidence (0/False are); invalid score is a recorded
gate failure, not a crash or claim. choose_tier parks on
respelled external waits and unmeasured latency. MicroLoop
max_stagnant must be a positive int (0 stopped after one
evidence cycle; NaN never stopped).

## Backtest (all-logs definition, anonymized aggregates)
Degenerate probe set re-run after fix: all shapes refused /
gate-failed / parked; normal paths unchanged (baseline degree
31, paraphrase proxy claim, zero-result evidence). No caller
outside tests in repo. Full module suite: 489 tests pass
(includes one untracked other-workstream test file, not
committed). Degrees held soul 81 / vessel 90 / proof 31.

## Competition idea (not run)
Same degenerate probe set against a second-family
implementation of proxy_guard + ledger, scored blind;
disagreement shapes become new probe cases. Cost: one cycle;
owner time: zero unless shapes disagree on human-evidence
routing.
