# Decision-safety integrity (v1.124.0)

Constant: user P00. Proof hole: the standing-stop gate itself
(spending / external sending / irreversible / people-contract never
proxied) could be passed by respelling or by invalid measurement,
in both gate copies (modules/decision_safety.py and the starter
crucible/core copies the pilot actually runs).

## Measured before

- Zero-width and fullwidth respellings of "send" passed the text
  scan and `proxy_decision` routed to proxy under a forbidding
  envelope. Fullwidth "$50000" extracted no body amount.
- Declared amount -50000 scored reversibility 0 and routed proxy.
- `authority_check` allowed: NaN amount under a cap, NaN cap,
  bare-string categories "spending" (iterated as characters),
  bare-string forbidden_categories, respelled " External Sending ",
  bool amount. `hard_gates` as a list crashed.
- `rollback_cost=" impossible "` crashed with ValueError; negative
  past_overturns scored as safest.

## Dialectic

- Premise "callers pass controlled vocabulary and sane numbers":
  fell. This gate exists precisely for untrusted declarations;
  NaN is a failed measurement, and it inverted to allowed.
- Premise "exact-spelling matching is the tripwire limit": fell for
  formatting variants (NFKC + format-char strip, as docs/116);
  paraphrase evasion survives, undecided, still a tripwire.
- Premise "invalid input should raise": fell for the authority
  verdict; safest verdict (deny / owner) keeps the gate total.
  Competition: raise vs coerce vs safest-verdict; safest won.
- Premise "this closes the owner-stop hole": fell. Declared-flag
  routing, synonym categories, and real-world proxy outcomes stay
  unmeasured. Inventory increment 0; proof 31 held.

## Change

Both copies: scan and amount extraction normalize NFKC and strip
format characters first. Reversibility: bool/NaN/inf/negative/
non-numeric components max at 1.0 and are named in `invalid`;
"impossible" canonicalizes whitespace/case; whitespace-only revert
method counts as missing. Authority: non-mapping envelope/action,
non-finite or negative amount/cap, non-list categories, non-string
category, and non-mapping hard_gates all deny with reasons; bare
string is one category; category identity folds case, spaces and
hyphens to the snake form. Invalid declared amount routes owner
instead of vanishing into max().

Falsifier: any measured shape still routing proxy/allowed, or a
normal safe decision newly routing owner, rolls this back.
Backtest: normal safe proxy and dangerous owner unchanged; caller
shapes in starter core/proxy unchanged. Update, not Evolution.
