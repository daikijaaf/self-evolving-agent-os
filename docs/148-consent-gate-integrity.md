# Consent gate integrity (v1.150.0)

Constant served: user (P00). Proof hole closed: the cross-owner
aggregate release could publish one owner's value while claiming
k-anonymity, which breaks the consent promise the gate exists to keep.
Inventory unit: "respelled identity is one owner for k" is now stated
and tested; third-party application is not observed, so this is
record_only, inventory stays ~zero/unmeasured. Owner time cost this
cycle: 0 minutes asked. Queue additions: none.

## Premise attack

- Premise: distinct owner strings are distinct owners.
  Counterexample measured before the fix: "alice", " Alice " and
  "ALICE" each granted and contributed 10; release at k=3 published
  owners=3, sum=30. One person was the whole cohort. Fate: fallen.
- Premise: value < 0 rejects bad values.
  Measured: NaN and inf contributions were accepted and released as
  NaN/inf sums; the dominance guard compared against NaN and silently
  passed. Fate: fallen.
- Premise: constructor parameters are well-formed.
  Measured: k=2.5, clip_value=-1/NaN, epsilon=NaN released NaN,
  epsilon=inf crashed with ZeroDivisionError, empty/None owners
  counted toward k, count=True/1.9 truncated, a bare-string scopes
  argument granted per-character scopes, string expiry crashed
  contribute. Fate: fallen.
- Premise: k-anonymity plus dominance plus optional clipped Laplace
  noise is an honest aggregate-only rule once identity and numbers
  are canonical. Unchanged. Fate: survived.
- Undecided: true alias accounts (different ids, same person) cannot
  be detected by spelling; that needs operator identity proofing,
  not claimed here. Secure aggregation remains design-only.

## Fix

`modules/scale.py` ConsentGate: owner/scope/metric identity is
canonical (NFKC, format-character strip, casefold, whitespace
collapse) at grant, revoke, contribute and release; k must be an
int >= 2 (revalidated at release against mutation); max_dominance,
clip_value and epsilon must be finite (clip/epsilon positive);
value must be finite >= 0 and count a positive int; scopes must be
a non-empty collection, not a bare string; expiry/now must be
finite numbers; malformed contribution records are refused.

Competition idea considered: raise k by default instead of fixing
identity. Rejected: a larger k is still inflatable by respelling;
the defect was identity, not the threshold.

Backtest (all-logs/all-data definition): the degenerate shapes
above were replayed against the pre-fix code (alias release, NaN/inf
release, 8 further malformed shapes misbehaved) and the fixed code
(all refused or counted as one owner); module suite 573 tests OK
(PYTHONPATH=. discover). No private data used; aggregates only.

Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution:
no unknown-task improvement independently measured.
