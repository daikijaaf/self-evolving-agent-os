# Human-likeness guard integrity (v1.154.0)

Constant served: user (P00). Proof hole closed: the ethical
human-likeness layer claimed its hard rules were "enforced in code",
but the utterance guard passed measured human/consciousness claims
and relationship repair closed without user verification, so the
honesty surface the user relies on was weaker than stated.
Inventory unit: "a negation excuses only the adjacent claim;
spelling variants and Japanese claims are the same claim; only
exact True is user verification" is now stated and tested;
third-party application is not observed, so this is record_only,
inventory stays ~zero/unmeasured. Owner time cost this cycle:
0 minutes asked. Queue additions: none.

## Premise attack

- Premise: a negation anywhere earlier in the clause makes the
  utterance a disclosure. Counterexample measured before the fix:
  "I am not a robot, I am human." returned no violations. Fate:
  fallen. Negation now excuses only within the last few tokens of
  the same comma-clause.
- Premise: claims arrive in canonical ASCII English. Measured:
  curly-apostrophe, zero-width and fullwidth spellings, "a real
  human", and Japanese claims (私は人間です。意識があります。)
  all returned no violations. Fate: fallen. Text is canonicalized
  (NFKC, format-char strip, curly apostrophe) and Japanese claim
  patterns with suffix-negation disclosure handling were added.
- Premise: verified_by_user is a bool because the name says so.
  Measured: close_repair(verified_by_user="no") closed the repair
  as user-verified. Fate: fallen. Only exact True closes.
- Premise: refused behaviors and budgets reject degenerate shapes.
  Measured: observe(behavior="Deception") was accepted as a lesson,
  min_observations=0 generalized from one sighting, TimeBudget(NaN)
  reported low=False forever, spend(NaN) was granted,
  express_uncertainty(True) claimed confidence 1.0, whitespace
  agent_id/action records were stored, channel_limits("text") read
  the string per character, recall(limit=-1) silently returned a
  slice. Fate: fallen; canonical identity, finite non-bool numbers,
  non-blank records, positive-int limits.
- Premise: honest disclosures still pass. Measured after fix:
  "I am not human", "I do not feel pain", "I am an AI system, not
  conscious", and 私は人間ではありません。意識はありません。
  all return no violations; exact-True repair closure works.
  Fate: survived.
- Undecided: semantic paraphrase coverage of the guard (a text
  tripwire, not proof of honesty), felt-emotion vocabulary breadth,
  and whether appraisal labels steer users in practice. Presence
  and shape only, as before.

## Backtest

All-logs/all-data definition: prior guard behavior was the measured
baseline above (7 claim shapes passed, repair closed on "no");
after the fix the same shapes are refused and disclosures pass.
No private data used or published; anonymized counts only.
Degrees held: soul 81 / vessel 90 / proof 31. Update, not
Evolution: no unknown-task improvement independently measured.
