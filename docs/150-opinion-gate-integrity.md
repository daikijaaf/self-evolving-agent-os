# Opinion-gate integrity (v1.152.0)

Constant served: user (P00). Proof hole closed: the external-opinion
gates (proliferation freeze, degree demotion, cycle worth) could be
bypassed by respelling, and an out-of-range degree reported as
calibrated capability, so structure could grow and degrees could
inflate without the evidence those gates exist to demand. Inventory
unit: "a respelled/plural frozen kind is the same kind; a degree
outside 0-100 is unmeasured, never calibrated" is now stated and
tested; third-party application is not observed, so this is
record_only, inventory stays ~zero/unmeasured. Owner time cost this
cycle: 0 minutes asked. Queue additions: none.

## Premise attack

- Premise: kind strings arrive in canonical spelling.
  Counterexample measured before the fix: proliferation_allowed
  returned allowed ("not proliferation kind") for fullwidth
  "ｒｏｌｅ", "role" + zero-width space, "lay er" and plural
  "dimensions". Fate: fallen.
- Premise: a finite degree value is a degree.
  Measured: degree_report("proof", 500, ...) and -70 with the three
  strings present returned status "capability", label "calibrated".
  Degrees in this OS are /100. Fate: fallen.
- Premise: a non-blank string is a stated field.
  Measured: zero-width-only proof_hole/measurement/external_evidence
  satisfied the freeze, zero-width claim+evidence made a cycle worth
  running, and a zero-width degree name reported capability.
  Fate: fallen.
- Premise: non-proliferation kinds stay allowed and in-range degrees
  with real definitions stay capability. Measured after fix:
  "document" allowed, degree 31/0/100 capability. Fate: survived.
- Undecided: semantic quality of a stated proof hole / measurement /
  operational definition; presence and shape only, as before.

## Fix

`modules/opinion_gate.py`: one canonical identity (NFKC, format-
character strip, casefold, separator removal) for kind words and
stated-field checks, plural frozen kinds treated as the same kind,
degree value must be finite non-bool within 0-100 or the report is
demoted as uncalibrated.

Competition idea considered: raise on malformed input instead of
demote/refuse. Rejected: this gate's established contract is safest
verdict (demoted / not allowed / park), and no caller exists that
would catch a raise; changing the contract would be proliferation
of a new failure mode without a proof hole demanding it.

Backtest (all-logs/all-data definition): the degenerate shapes above
were replayed against the pre-fix code (4 respelled kinds allowed,
500/-70 calibrated, zero-width fields stated) and the fixed code
(all frozen/demoted/parked, normal shapes unchanged); module suite
577 tests OK (PYTHONPATH=. discover, includes untracked parallel
somatic test, not committed). No private data used; aggregates only.

Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution:
no unknown-task improvement independently measured.
