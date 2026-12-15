# Pseudo-embodiment gate integrity (v1.151.0)

Constant served: user (P00). Proof hole closed: the tighten-only
pseudo-organ gates could be bypassed by respelling, and an unmeasured
(NaN) signal was read as a maximal one, so the gate that exists to
protect the owner could silently proceed. Inventory unit: "respelled
action/trait is the same action/trait; NaN is unmeasured, never
maximal" is now stated and tested; third-party application is not
observed, so this is record_only, inventory stays ~zero/unmeasured.
Owner time cost this cycle: 0 minutes asked. Queue additions: none.

## Premise attack

- Premise: action_kind strings arrive in canonical spelling.
  Counterexample measured before the fix: body gate returned
  "proceed" for " Spending ", "SPENDING" and "external sending";
  only exact "spending"/"external_sending" hit the hard stop.
  Fate: fallen.
- Premise: clamping bounds bad numbers.
  Measured: _clamp(NaN) returned the maximum (max/min against NaN),
  so NaN valence/arousal/confidence became valence=1.0, arousal=1.0,
  and a NaN association delta surfaced as a hypothesis. A NaN
  resource_state compared false against every threshold and the body
  gate proceeded. Fate: fallen.
- Premise: sensitive-trait refusal by lowercased exact match is
  enough. Measured: " race ", "mental-health", "mental health",
  fullwidth and zero-width spellings were all learned as preferences.
  Fate: fallen.
- Premise: constructor parameters are well-formed. Measured:
  half_life_s=0 crashed state() with ZeroDivisionError, negative
  half-life made old observations grow, NaN half-life returned NaN
  state with credibility 0.8, surface_threshold=-1 surfaced
  everything, NaN budget/queue produced a reading with
  budget_left=1.0. Fate: fallen.
- Premise: tighten-only gates plus owner correction plus
  hypothesis-only surfacing is the right shape once identity and
  numbers are canonical. Unchanged. Fate: survived.
- Undecided: appraisal accuracy and incubation value remain
  unmeasured; this cycle hardens the gate, it does not calibrate
  the proxies.

## Fix

`modules/pseudo_embodiment.py`: action/trait/key/tag identity is
canonical (NFKC, format-character strip, casefold, separator
collapse) at both gates, sensitive refusal, preference learn/predict,
association and implicit update; _clamp refuses non-finite input
instead of returning the maximum; budget_total, half_life_s,
surface_threshold, decay, queue/context, valence/arousal/confidence
and deltas must be finite and in range (revalidated where mutation
could bypass); gates fail closed (defer/owner) on malformed or
felt/conscious-claiming state; bare-string tags/values, unknown
sources and out-of-range hours are refused; malformed stored
observations/associations are unmeasured, not maximal.

Competition idea considered: drop the pseudo organs as uncalibrated.
Rejected for this cycle: the defect measured was gate bypass, not
calibration; removing the module is a scope decision for the owner,
and the tighten-only boundary is load-bearing in the 7-layer model.

Backtest (all-logs/all-data definition): the degenerate shapes above
were replayed against the pre-fix code (hard-stop respelling
proceeded, NaN emotion maximal, 5 sensitive respellings learned,
half-life crash/growth/NaN) and the fixed code (all refused, owner,
or defer); module suite 576 tests OK (PYTHONPATH=. discover).
No private data used; aggregates only. Skill-sync gate last-50
measured before this commit: 40 code commits, 40 synced, 0 waived,
0 blocked, accounted rate 1.0.

Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution:
no unknown-task improvement independently measured.
