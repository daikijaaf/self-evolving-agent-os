# Long-horizon governance integrity (v1.153.0)

Constant served: user (P00). Proof hole closed: the long-horizon
governance gates (institution amendment, spending authority, handover
completeness, escrow design, succession readiness) passed degenerate
shapes, so a rule could enact itself with no voters, authority could
allow a NaN amount, and succession could report ready on a future or
NaN drill. Inventory unit: "no voters, no enactment; a non-finite or
negative amount is never within authority; only exact True approves;
a future/NaN drill is unmeasured, never ready" is now stated and
tested; third-party application is not observed, so this is
record_only, inventory stays ~zero/unmeasured. Owner time cost this
cycle: 0 minutes asked. Queue additions: none.

## Premise attack

- Premise: quorum arithmetic implies somebody voted.
  Counterexample measured before the fix: with no role holders,
  eligible=0, cast=0, quorum_needed=0, and enact returned enacted
  True, rule version 2. Fate: fallen.
- Premise: amount > limit is the only way authority fails.
  Measured: check_authority allowed NaN and negative amounts, and a
  NaN authority limit allowed 1e9 (NaN comparisons are False).
  Fate: fallen.
- Premise: vote approve is a bool because the signature says so.
  Measured: vote(approve="no") recorded True and enacted.
  Fate: fallen.
- Premise: a non-empty ref states a handover item and the secret
  tripwire sees secrets. Measured: zero-width refs scored
  completeness 1.0; "pass word: ...", fullwidth password and
  spaced-out password were accepted. Fate: fallen.
- Premise: escrow/succession numbers are sane numbers.
  Measured: threshold 2.5 with NaN drill interval validated clean;
  last_drill_at in the far future or NaN reported ready True.
  Fate: fallen.
- Premise: normal shapes still pass. Measured after fix: held role
  + exact True vote enacts, amount at limit allowed, full package +
  drill 30d ago ready. Fate: survived.
- Undecided: semantic quality of statements/refs/recovery steps;
  presence and shape only, as before. Memory/twin/sensing sections
  of the module were not audited this cycle.

## Fix

`modules/long_horizon.py`: finite non-bool guards on quorum, role
authority limit/term, amounts, escrow intervals and drill time;
enactment requires at least one eligible voter and one cast vote;
approve must be exactly bool; stated-field check (NFKC, format
characters stripped) for amendment statements and handover refs;
secret tripwire compares canonical words (NFKC, separators removed,
casefolded) for refs and escrow field names; escrow threshold must
be an int; future drill is a readiness problem.

Competition idea considered: raise on malformed authority amounts
instead of returning allowed False. Rejected: check_authority's
established contract is a verdict dict whose safe value is False,
matching the unknown-role path; a raise would be a new failure mode
for callers with no proof hole demanding it.

Backtest (all-logs/all-data definition): the degenerate shapes above
were replayed against the pre-fix code (zero-voter enactment, NaN
authority, "no" approving, zero-width completeness 1.0, future/NaN
drill ready) and the fixed code (all refused/rejected/not-ready,
normal shapes unchanged); module suite 584 tests OK (PYTHONPATH=.
discover, includes untracked parallel somatic test, not committed).
No private data used; aggregates only.

Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution:
no unknown-task improvement independently measured.
