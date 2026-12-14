# Auth-gate integrity (v1.137.0)

Constant served: user (P00). Proof hole named: dashboard remote
auth in modules/vessel_hardening.py AuthGate, wired into
starter/chief/dashboard.py, a different parent from soul proxy
(docs/133) and proof actions (docs/132). Classification: Update,
not Evolution; gate hardening is detached accumulation
(docs/87/88), not phase-one progress. Inventory increment: none
observed (real inventory stays approximately zero). Owner time
this cycle: 0 minutes; no queue addition.

## Premise attack
- Premise: the per-source rate limit bounds bearer guessing.
  Counterexamples measured 2026-12-15: window=-1 or window=NaN
  made every recorded failure expire instantly (now-t < window
  never true), so after 15 wrong attempts the correct token was
  still accepted and the limit never engaged. Fate: fallen.
- Premise: lockout, once engaged, holds for its window.
  Counterexample: now=NaN or now=inf cleared the failure list
  and the correct token authenticated during lockout. Caller
  supplies now in tests; production defaults to time.time, so
  this is defense in depth, not a live bypass. Fate: fallen.
- Premise: degenerate config fails loudly. Counterexamples:
  session_ttl=inf/NaN crashed issue_session with OverflowError /
  ValueError at first use, not at construction; a non-string
  token crashed with AttributeError/TypeError; a non-string
  header crashed check_bearer. Fate: fallen.
- Premise: hardening raises the vessel degree. Counterargument:
  no field traffic measurement exists for this gate; degree 90
  is a held constant. Fate: fallen; degrees held soul 81 /
  vessel 90 / proof 31.
- Competition: clamp window to a default / coerce to unmeasured /
  raise at construction. Raise won: silently substituting a
  window the operator did not choose hides a broken config
  pipeline (docs/128 precedent); an auth control must fail
  closed and loud. Degenerate now/header return False instead
  of raising, because those arrive per-request.

## Change
AuthGate validates at construction: token is a string of at
least 16 characters, session_ttl and window are finite numbers
> 0, max_failures is a non-bool int >= 1. check_bearer and
check_session return False on non-finite/non-numeric now;
non-string headers never authenticate; issue_session raises on
non-finite now; session expiry must be finite. Normal shapes
unchanged: bearer, session, and rate-limit tests pass as before.

## Backtest
All-logs definition: callers searched repo-wide; AuthGate is
constructed in starter/chief/dashboard.py with defaults and in
its test. Degenerate shapes above now refuse or read False;
valid shapes unchanged (18 module tests pass).
Labeled thought data: this doc's premise fates
(fallen/fallen/fallen/fallen).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
