"""Integral inventory ledger (docs/92).

Owner problem (docs/87): derivative judgment (situation-indexed
capacity, stops when the owner stops) must become integral
inventory (keeps producing without the owner). Record count is
not inventory: gate-hardening commits accumulated for weeks while
observed third-party application stayed at zero.

Provisional unit (constructed, owner confirmation pending, so
counts here never raise proof): one judgment that a non-owner
applied correctly to a situation different from its origin,
verified by a family independent of both author and applier.

Hard rules:
- No named integration constant (user P00 > Revenue P0 >
  transaction P1) means detached accumulation, capped, never
  phase progress.
- Same-family application is a correlated observer (docs/91),
  discounted to record-only, not inventory.
- Author- or applier-judged correctness is circular: record-only.
- Owner time is a cost to reduce, not an input: unrecorded owner
  minutes are unmeasured (None), never zero.
- A cycle that names neither an inventory unit nor a proof hole
  is detached, however much it produced.
"""
from __future__ import annotations

import math
import unicodedata


def _canon(value):
    # docs/131: identity is NFKC + format-char strip + casefold.
    # Measured before: strip+casefold let "claude\\u200b" and
    # fullwidth spellings evade same-family/owner checks and
    # count as inventory; a zero-width situation suffix counted
    # as a new situation.
    if not isinstance(value, str):
        return ""
    text = unicodedata.normalize("NFKC", value)
    text = "".join(c for c in text
                   if unicodedata.category(c) != "Cf")
    return text.strip().casefold()

def _finite_total(values):
    if not values:
        return None
    total = sum(values)
    return total if math.isfinite(total) else None


CONSTANTS = ("user", "Revenue", "transaction")  # P00 > P0 > P1
PROOF = 0.31  # held; provisional unit cannot raise it
PARENT_SUBHOLE_CAP = 3  # docs/107, constructed threshold


def classify_application(entry):
    """Classify one claimed application of a recorded judgment.

    entry keys: judgment_id, constant, author_family,
    applier_family, verifier_family, origin_situation,
    applied_situation, outcome (correct|incorrect|unknown).
    Returns {status: inventory|record_only|detached, reasons}.
    """
    reasons = []
    if not isinstance(entry, dict):
        return {"status": "detached",
                "reasons": ["entry is not a record"]}
    if entry.get("constant") not in CONSTANTS:
        return {"status": "detached",
                "reasons": ["no integration constant named"]}
    # docs/109: identity comparisons are canonical (strip+casefold).
    # Measured before: "Claude"/"claude " evaded same-family, "Owner"
    # evaded the owner check, " a " counted as a new situation, and
    # missing judgment_id/author_family still counted as inventory,
    # so independence was claimed where it could not be checked.
    canon = _canon
    author = canon(entry.get("author_family"))
    applier = canon(entry.get("applier_family"))
    verifier = canon(entry.get("verifier_family"))
    if not canon(entry.get("judgment_id")):
        reasons.append("judgment unnamed (unattributable)")
    if not author:
        reasons.append("author unnamed (independence uncheckable)")
    if not applier or applier == "owner":
        reasons.append("applier is owner or unnamed")
    if applier and applier == author:
        reasons.append("same-family application (correlated)")
    if not verifier or verifier == "owner" or \
            verifier in (author, applier):
        reasons.append("correctness not independently verified")
    if not canon(entry.get("applied_situation")) or \
            canon(entry.get("applied_situation")) == \
            canon(entry.get("origin_situation")):
        reasons.append("not applied outside origin situation")
    if entry.get("outcome") != "correct":
        reasons.append("outcome not observed correct")
    if reasons:
        return {"status": "record_only", "reasons": reasons}
    return {"status": "inventory", "reasons": []}


def ledger_summary(entries):
    """Aggregate applications; unmeasured stays None, never 0."""
    if isinstance(entries, (str, bytes, dict)) or \
            not hasattr(entries, "__iter__"):
        raise ValueError("entries must be a list of records")
    entries = list(entries)
    counts = {"inventory": 0, "record_only": 0, "detached": 0}
    by_constant = {c: 0 for c in CONSTANTS}
    owner_minutes = []
    saved_minutes = []
    seen_units = set()
    duplicates = 0
    invalid_minutes = 0
    for e in entries:
        result = classify_application(e)
        if result["status"] == "inventory":
            # docs/109: the same judgment applied by the same family
            # in the same situation is one observed unit, however
            # many times the row is replayed (measured: 2 rows -> 2).
            key = tuple(_canon(e.get(k)) for k in
                        ("judgment_id", "applier_family",
                         "applied_situation"))
            if key in seen_units:
                duplicates += 1
                result = {"status": "record_only",
                          "reasons": ["duplicate observed unit"]}
            else:
                seen_units.add(key)
        counts[result["status"]] += 1
        if result["status"] == "inventory":
            by_constant[e["constant"]] += 1
        if not isinstance(e, dict):
            # docs/136: a malformed row is detached, counted; it
            # must not crash the whole summary (measured:
            # AttributeError lost every other row's accounting).
            continue
        for field, bucket in (("owner_minutes", owner_minutes),
                              ("owner_minutes_saved_measured",
                               saved_minutes)):
            value = e.get(field)
            if value is None:
                continue
            # Negative/non-numeric minutes are not a measurement
            # (measured: -500 summed as owner time); unmeasured.
            if isinstance(value, bool) or \
                    not isinstance(value, (int, float)) or \
                    not math.isfinite(value) or value < 0:
                invalid_minutes += 1
            else:
                bucket.append(value)
    total = len(entries)
    return {
        "entries": total,
        "duplicate_units": duplicates,
        "invalid_minutes": invalid_minutes,
        **counts,
        "inventory_by_constant": by_constant,
        "detached_share": (counts["detached"] / total) if total else None,
        # None = unmeasured, not zero (docs/91). docs/166: finite
        # rows can still sum to inf (1e308 + 1e308 measured); an
        # infinite total is not a measurement, so it is None.
        "owner_minutes_total": _finite_total(owner_minutes),
        "owner_minutes_saved_measured": _finite_total(saved_minutes),
        "unit_status": "constructed, owner confirmation pending",
        "proof": PROOF,
    }


def cycle_accounting(cycle):
    """Account one evolution cycle against docs/87/88.

    cycle keys: constant, inventory_units (int), proof_hole (str),
    proof_measurement, proof_falsifier, owner_minutes,
    queue_additions [{item, why_owner}].
    A cycle naming no constant, or neither inventory nor a proof
    hole, is detached; a hole without measurement and falsifier
    is naming, not closing (docs/96). Queue additions without why_owner are
    rejected: owner time is priced, the governor applies to the
    owner's labor too.
    """
    problems = []
    if not isinstance(cycle, dict):
        cycle = {}
        problems.append("cycle is not a record")
    if cycle.get("constant") not in CONSTANTS:
        problems.append("no integration constant named")
    units = cycle.get("inventory_units")
    # bool is an int subclass; True is not one observed unit.
    if units is not None and (isinstance(units, bool)
                              or not isinstance(units, int) or units < 0):
        problems.append("inventory_units is not a non-negative count")
        units = 0
    hole = cycle.get("proof_hole")
    # docs/166: blankness is visible blankness (_canon strips Cf).
    # Measured before: hole/measurement/falsifier of only ZWSP/BOM
    # accounted a cycle, and measurement=123 / falsifier=True were
    # str()-coerced into named commitments. Invisible or non-string
    # text names nothing (docs/96); stored text is never mutated.
    if hole is not None and not (isinstance(hole, str)
                                 and _canon(hole)):
        problems.append("proof_hole is not a named hole")
        hole = None
    if hole and not (_canon(cycle.get("proof_measurement"))
                     and _canon(cycle.get("proof_falsifier"))):
        # docs/96: naming is necessary, not closing. A hole claim
        # without how it is measured and what result would falsify
        # or stop the cycle is a same-family proxy loophole: any
        # string ("x") accounted a cycle and exempted empty spin.
        problems.append("proof hole named without measurement/falsifier")
    if not units and not hole:
        problems.append("names neither inventory unit nor proof hole")
    queue = cycle.get("queue_additions", [])
    if not isinstance(queue, (list, tuple)):
        problems.append("queue_additions is not a list")
        queue = []
    rejected_queue = [q.get("item") if isinstance(q, dict) else q
                      for q in queue
                      if not (isinstance(q, dict)
                              and _canon(q.get("why_owner")))]
    owner_minutes = cycle.get("owner_minutes")
    if owner_minutes is not None and (
            isinstance(owner_minutes, bool)
            or not isinstance(owner_minutes, (int, float))
            or not math.isfinite(owner_minutes)
            or owner_minutes < 0):
        # NaN claimed owner_time_measured=True before (docs/131):
        # a failed measurement is unmeasured, never measured.
        problems.append("owner_minutes is not a finite "
                        "non-negative measurement")
        owner_minutes = None
    if rejected_queue:
        problems.append("queue additions without why_owner: "
                        + ", ".join(str(i) for i in rejected_queue))
    return {
        "status": "detached" if problems else "accounted",
        "problems": problems,
        "constant": cycle.get("constant"),
        "inventory_units": units or 0,
        "proof_hole": hole,
        # Unrecorded owner time is unmeasured, never zero.
        "owner_minutes": owner_minutes,
        "owner_time_measured": owner_minutes is not None,
        "rejected_queue": rejected_queue,
    }


# --- History backtest (docs/94): detached share, measured as bounds ---
# Subject keywords are a proxy for intent, authored by the same family
# being measured, so this never counts inventory and never raises
# proof. Gate-hardening share is a lower bound on detached work
# (docs/87/88 name it detached); proof/problem shares are an upper
# bound on accounted work (a subject can mention proof while closing
# no hole). Unclassified stays unmeasured, never silently detached.
_GATE = ("skill-sync",)
_PROOF = ("backtest", "proof", "holdout", "gold", "blind", "measured")
_PROBLEM = ("problem", "contradiction", "observer", "inventory",
            "derivative", "purpose-function", "vision-definition")


def classify_commit_subject(subject):
    # docs/136: a non-string subject is unclassified/unmeasured,
    # never a crash and never silently detached.
    s = subject.lower() if isinstance(subject, str) else ""
    if any(k in s for k in _GATE):
        return "gate_hardening_detached"
    if any(k in s for k in _PROBLEM):
        return "problem_statement"
    if any(k in s for k in _PROOF):
        return "proof_measurement"
    return "unclassified_unmeasured"


def history_backtest(subjects):
    # docs/166: a dict iterated its keys as subjects (measured:
    # {"proof measured": 1} counted a commit); like ledger_summary
    # and cycle_governor history, a mapping is not a batch.
    if isinstance(subjects, (str, bytes, dict)) or \
            not hasattr(subjects, "__iter__"):
        subjects = []
    subjects = list(subjects)
    counts = {"gate_hardening_detached": 0, "problem_statement": 0,
              "proof_measurement": 0, "unclassified_unmeasured": 0}
    for s in subjects:
        counts[classify_commit_subject(s)] += 1
    total = len(subjects)
    return {
        "commits": total,
        **counts,
        # Bounds, not point claims (same-family proxy, docs/94).
        "detached_share_lower_bound":
            counts["gate_hardening_detached"] / total if total else None,
        "accounted_share_upper_bound":
            (counts["problem_statement"] + counts["proof_measurement"])
            / total if total else None,
        "inventory_units": 0,  # subjects record no third-party use
        "proof": PROOF,
    }


# --- Pre-work cycle governor (docs/95) ---
# docs/94 decided gate hardening is not a default filler, but
# cycle_accounting only labels a cycle after the work is done.
# The governor moves the same rule before work: a proposal naming
# no constant, or neither an inventory unit nor a proof hole, is
# blocked, not recorded detached afterwards. Unclassified history
# stays unmeasured: it neither blocks nor allows by itself.
def cycle_governor(proposed, prior_statuses=(), prior_audits=()):
    """Decide allow/block before a cycle starts.

    proposed: same keys as cycle_accounting. prior_statuses:
    recent cycle statuses, newest last; two consecutive
    evidence-free (detached) cycles stop the next one too
    (empty-spin rule), unless it names a proof hole.
    Returns {decision: allow|block, reasons, accounting}.
    """
    # docs/136: missing history is empty history, not a crash;
    # it neither blocks nor allows by itself.
    if not hasattr(prior_statuses, "__iter__") or \
            isinstance(prior_statuses, (str, bytes, dict)):
        prior_statuses = ()
    if not hasattr(prior_audits, "__iter__") or \
            isinstance(prior_audits, (str, bytes, dict)):
        prior_audits = ()
    prior_audits = list(prior_audits)
    accounting = cycle_accounting(proposed)
    reasons = list(accounting["problems"])
    # docs/97: repeating a hole whose last audit is unclosed, or
    # falsified under the identical measurement/falsifier, reuses
    # one commitment as perpetual exemption. Close it, or change
    # the commitment, first.
    if not isinstance(proposed, dict):
        proposed = {}
    hole = _canon(proposed.get("proof_hole"))
    for audit in reversed(list(prior_audits)):
        if not isinstance(audit, dict):
            continue
        if hole and _canon(audit.get("proof_hole")) == hole:
            if audit.get("status") == "unclosed_unmeasured":
                reasons.append("same proof hole unclosed from a "
                               "prior cycle: report its measurement "
                               "before repeating it")
            elif audit.get("status") == "falsified" and \
                    _canon(audit.get("measurement")) == \
                    _canon(proposed.get("proof_measurement")) and \
                    _canon(audit.get("falsifier")) == \
                    _canon(proposed.get("proof_falsifier")):
                reasons.append("same proof hole falsified under the "
                               "identical commitment: change the "
                               "measurement or falsifier")
            break
    # docs/107: sub-hole decomposition evades the exact-string rule
    # above. Measured: seven consecutive extractor sub-hole cycles
    # (docs/100-106) each closed its own sub-hole while the parent
    # hole, real recall on new frozen human gold, stayed unmeasured
    # and inventory stayed 0. A parent hole therefore caps its
    # sub-holes: after PARENT_SUBHOLE_CAP prior audits under the
    # same parent with no parent closure recorded, the next cycle
    # under that parent must measure/close the parent itself
    # (closes_parent=True) or move to a different hole. The cap is
    # constructed, not measured optimal; parent identity is
    # self-declared, so omitting parent_hole remains an open
    # evasion (undecided, not silently claimed covered).
    parent = _canon(proposed.get("parent_hole"))
    if parent and proposed.get("closes_parent") is not True:
        same_parent = [a for a in prior_audits
                       if isinstance(a, dict)
                       and _canon(a.get("parent_hole")) == parent]
        if len(same_parent) >= PARENT_SUBHOLE_CAP and not any(
                a.get("parent_closed") is True for a in same_parent):
            reasons.append(
                "%d sub-hole cycles under parent %r with parent "
                "still unclosed: measure the parent or change hole"
                % (len(same_parent), parent))
    recent = list(prior_statuses)[-2:]
    if len(recent) == 2 and all(s == "detached" for s in recent) \
            and not proposed.get("proof_hole"):
        reasons.append("two evidence-free cycles: stop, "
                       "next cycle must name a proof hole")
    return {"decision": "block" if reasons else "allow",
            "reasons": reasons, "accounting": accounting,
            "proof": PROOF}


# --- Post-cycle closure audit (docs/97) ---
# docs/96 made a hole claim carry measurement+falsifier, but
# nothing checked afterwards: the identical proposal was allowed
# indefinitely, including as empty-spin exemption. Closure is
# still same-family self-report, so it never raises proof; it
# only makes an unclosed commitment visible and non-repeatable.
def closure_audit(proposed, outcome=None):
    """Audit one finished cycle against its pre-registered claim.

    outcome keys: measurement_result (str), falsifier_triggered
    (bool). Missing outcome/result/flag is unclosed_unmeasured,
    never closed (docs/91). A proposal that was itself detached
    is not_auditable: there was no commitment to close.
    """
    # docs/136: non-record proposal/outcome read as absent
    # (not_auditable / unclosed_unmeasured), never a crash.
    if not isinstance(proposed, dict):
        proposed = {}
    if not isinstance(outcome, dict):
        outcome = {}
    accounting = cycle_accounting(proposed)
    hole = accounting["proof_hole"]
    base = {"proof_hole": hole, "proof": PROOF,
            "parent_hole": proposed.get("parent_hole"),
            "parent_closed": bool(outcome.get("parent_closed")
                                  is True),
            "measurement": proposed.get("proof_measurement"),
            "falsifier": proposed.get("proof_falsifier")}
    if accounting["status"] != "accounted" or not hole:
        return {**base, "status": "not_auditable",
                "reasons": accounting["problems"] or ["no proof hole"]}
    outcome = outcome or {}
    result = outcome.get("measurement_result")
    triggered = outcome.get("falsifier_triggered")
    # docs/166: a ZWSP-only result closed the audit before;
    # invisible text reports no measurement (docs/97).
    if not _canon(result) or not isinstance(triggered, bool):
        return {**base, "status": "unclosed_unmeasured",
                "reasons": ["measurement result or falsifier flag "
                            "not reported"]}
    if triggered:
        return {**base, "status": "falsified",
                "reasons": ["pre-registered falsifier triggered"]}
    return {**base, "status": "closed", "reasons": []}
