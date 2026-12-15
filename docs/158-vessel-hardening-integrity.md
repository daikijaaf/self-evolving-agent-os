# Vessel-hardening integrity (v1.160.0)

Constant served: user (P00). modules/vessel_hardening.py is the
sandbox / transport+Raft-lite / Shamir escrow / Ed25519 skill
signing / installer / cost-meter layer; AuthGate was hardened in
docs/134, the rest was not. Proof hole closed: degenerate shapes
passed the allowlist, made escrow immortal, forged signatures
under an identity key, skipped the trust check, and poisoned cost
measurement. Gate hardening, recorded as detached accumulation
under docs/87/88, not phase-one progress. Inventory increment:
none claimed. Owner-time cost: zero; no queue addition.
Soul 81 / vessel 90 / proof 31 held. Update, not Evolution
(no unknown-task improvement measured).

## Measured before (2026-12-16 probe, this cycle)

- SandboxPolicy(allowed_programs="python3") made membership a
  substring test: run_sandboxed(["py", ...]) passed the allowlist
  and attempted exec (FileNotFoundError). timeout NaN and
  memory_mb=-1 constructed silently; non-str argv tail crashed.
- Escrow(expires_at=NaN).reconstruct(now=inf) returned the secret:
  NaN expiry never expires. Duplicate holders collapsed in the
  share dict (2 shares for 3 claimed holders). The same share
  under two approved holder names crashed ValueError instead of a
  refusal. shamir_split(secret, k=True, 3) returned plaintext
  shares (k=1); shamir_reconstruct([b"\x00secret"]) returned
  b"secret" (x=0 y-values are the secret); mismatched share
  lengths crashed IndexError; empty secret split/reconstructed.
- RaftLite(["a","a","b"]) collapsed to 2 nodes, quorum 2 of a
  claimed 3; elect("zzz") crashed KeyError. LoopbackTransport(b"")
  signed and verified with an empty key.
- ed25519_keypair(b"") silently generated a random keypair;
  1-byte seeds were accepted. Identity public key forgery:
  A=(0,1), choose S, R=[S]B, signature verified for any message.
  verify_skill_manifest(trusted_public_hex="") skipped the trust
  check (falsy) and returned ok; uppercase hex of the same key
  was refused as untrusted.
- CostMeter.record("r", -1000, 0, NaN, outcome="no",
  price_per_1k=-1) reported outcomes=1, tokens=-1000,
  seconds=NaN. verify_install(python_version="3.11") crashed
  TypeError.

## Premise attack

1. "Callers pass well-typed config." Fallen: every surface above
   accepted the degenerate shape and either claimed, crashed, or
   silently disabled its control. Counterexample: substring
   allowlist and NaN escrow expiry.
2. "A verified signature means a real signer." Fallen for
   small-order public keys: identity A verifies a forged
   signature for any message; empty trusted key skipped trust.
3. "Hardening raises proof." Fallen: no unknown-task, calibration
   or field measurement changed; proof 31 held, detached cap
   applies. Side-channel resistance of pure-Python Ed25519 and
   real network/container isolation stay undecided/out of scope
   as the module header already states.

Competition: coerce (wrap string allowlist in a tuple, lowercase
hex only) vs raise vs safest refusal. Raise won at construction
and record points (docs/134/143 pattern); refusal dicts where the
established contract returns them (run_sandboxed, Escrow.
reconstruct, verify_skill_manifest); byte comparison for trusted
keys so respellings of the same key survive.

## Labeled thought data (input -> required label)

- SandboxPolicy(allowed_programs="python3") -> refuse at construct
- run_sandboxed(["py", ...], allowlist ("python3",)) -> refused
- Escrow(expires_at=NaN) / reconstruct(now=NaN) -> refuse
- shamir_split k=True, x=0 share, duplicate holders -> refuse
- identity/small-order public key signature -> verify False
- trusted_public_hex="" -> refused; uppercase same key -> ok
- CostMeter outcome="no" / negative tokens / NaN seconds -> refuse

## Change

modules/vessel_hardening.py: SandboxPolicy validates tuple
allowlists and finite positive bounds in __post_init__;
run_sandboxed refuses non-string argv and start failures as
refusals. Transport key >= 16 bytes; RaftLite unique node ids,
unknown candidate elects False. Shamir/Escrow: non-empty bytes
secret, exact-int k/n, x=0 and mismatched shares refused, unique
holders, finite expiry/now, a share counts only for its issued
holder. Ed25519: seed exactly 32 bytes (None = generate, sign
requires a seed), canonical on-curve point decoding, small-order
A/R rejected; trusted key compared as bytes, empty/malformed
refused. CostMeter validates measured non-negative values and
exact-bool outcome, est_tokens=0 now counted in calibration.
verify_install refuses malformed root/version as a failed check.

Backtest: normal shapes unchanged (RFC 8032 vector, sandbox run/
timeout/env-scrub, Raft elect/commit/partition, Shamir roundtrip,
escrow quorum/expiry, manifest tamper, cost actuals; full module
suite). Callers: tests + starter dashboard AuthGate only (grep
measured). Falsifier: any probe above still claims, or a normal
shape changes, rolls this back.
