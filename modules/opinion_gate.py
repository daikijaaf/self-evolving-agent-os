"""External-opinion gate (v1.55): winning critiques, encoded.

Collected 2026-12-12 from other AIs on the anonymized brief
(soul81 vessel90 proof31): Claude Opus API 34/100, free gateway
GPT-class 28/100, free Llama-3B 20/100; two free routes failed
(429, malformed). Consensus winners, encoded as gates below:
real evaluation is the release gate; freeze proliferation;
degrees need operational definitions or demotion; synthetic-only
training stops; autonomy scoped by demonstrated competence and
reversibility; cycle frequency is not progress. Losers rejected
in docs/50 with reasons (meta-learning, more synthetic data,
arbitrary role/skill cuts, abolishing separate loops).
"""
from __future__ import annotations
import math
import unicodedata


def _canon(v):
    # Identity for gate words: fullwidth, zero-width/format chars,
    # case and separators must not respell a frozen kind or a
    # stated field into a different (allowed / present) thing.
    if not isinstance(v, str):
        return ""
    t = unicodedata.normalize("NFKC", v)
    t = "".join(c for c in t
                if unicodedata.category(c) != "Cf")
    return "".join(c for c in t.casefold()
                   if c not in " \t\r\n-_/")


def _nonempty_str(v):
    return isinstance(v, str) and bool(_canon(v))


def _finite_number(v):
    return (isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(v))


def _count(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0

PROLIFERATION_KINDS = ("role", "skill", "dimension", "gate", "layer")


def proliferation_allowed(kind, proof_hole=None, measurement=None,
                          external_evidence=None):
    """New structure only if it closes a named proof hole, with a
    measurement plan and external evidence source. Else frozen."""
    if not _nonempty_str(kind):
        return {"allowed": False, "reason": "invalid kind: unmeasured"}
    canon = _canon(kind)
    if canon.endswith("s") and canon[:-1] in PROLIFERATION_KINDS:
        canon = canon[:-1]  # plural is the same frozen kind
    if canon not in PROLIFERATION_KINDS:
        return {"allowed": True, "reason": "not proliferation kind"}
    missing = [n for n, v in (("proof_hole", proof_hole),
                              ("measurement", measurement),
                              ("external_evidence", external_evidence))
               if not _nonempty_str(v)]
    if missing:
        return {"allowed": False,
                "reason": "proliferation freeze: missing " +
                          ",".join(missing)}
    return {"allowed": True, "reason": "closes named proof hole"}


def degree_report(name, value, operational_definition=None,
                  predicts=None, validated_on=None):
    """A degree that cannot say what moves it, what it predicts,
    and where it was validated is demoted from capability
    reporting to an internal index, labeled uncalibrated."""
    missing = [n for n, v in
               (("operational_definition", operational_definition),
                ("predicts", predicts), ("validated_on", validated_on))
               if not _nonempty_str(v)]
    if not _nonempty_str(name):
        missing.append("name")
    # Degrees in this OS are /100; 500 or -70 with the three
    # strings present previously reported "capability/calibrated".
    if not _finite_number(value) or not (0 <= value <= 100):
        missing.append("value")
    if missing:
        return {"name": name, "value": value, "status": "demoted",
                "label": "uncalibrated internal index",
                "missing": missing}
    return {"name": name, "value": value, "status": "capability",
            "label": "calibrated", "missing": []}


def training_allowed(human_validated_examples, minimum=50):
    """Synthetic-only training is Goodhart: blocked until at
    least `minimum` human-validated examples are in the mix."""
    if not _count(human_validated_examples) or not (
            isinstance(minimum, int) and not isinstance(minimum, bool)
            and minimum >= 1):
        return {"allowed": False,
                "reason": "invalid counts: unmeasured"}
    ok = human_validated_examples >= minimum
    return {"allowed": ok,
            "reason": "human-validated floor met" if ok else
            f"synthetic-only blocked: {human_validated_examples}"
            f"/{minimum} human-validated"}


def autonomy_scope(competence_proof, reversible, irreversible=False):
    """Entrustment is intent, not competence. Scope by proof:
    unproven + irreversible = owner; unproven + reversible =
    shadow/proxy with journal; proven = autonomous."""
    if not _finite_number(competence_proof) or not (
            0 <= competence_proof <= 1) or not isinstance(
            reversible, bool) or not isinstance(irreversible, bool):
        return "owner"  # unmeasured competence never expands scope
    if irreversible or not reversible:
        return "owner" if competence_proof < 0.95 else "owner-confirm"
    if competence_proof < 0.5:
        return "shadow"
    if competence_proof < 0.8:
        return "proxy-journaled"
    return "autonomous"


def cycle_worth_running(falsifiable_claim=None,
                        external_evidence=None):
    """Frequency is not progress: a cycle runs only if it tests
    a falsifiable claim against external evidence; otherwise
    the time goes to building the evaluation set."""
    if _nonempty_str(falsifiable_claim) and _nonempty_str(
            external_evidence):
        return {"run": True, "reason": "falsifiable + external"}
    return {"run": False,
            "reason": "park: build evaluation set instead"}


def link_hit_rate(correct, corrected):
    """Identifiable only when correct outcomes are logged too;
    corrections-only logging made it unidentifiable (cap 60)."""
    if not _count(correct) or not _count(corrected):
        return {"hit_rate": None, "identifiable": False,
                "reason": "invalid counts: unmeasured"}
    total = correct + corrected
    if correct == 0 or total == 0:
        return {"hit_rate": None, "identifiable": False,
                "reason": "log correct outcomes, not only "
                          "corrections"}
    return {"hit_rate": correct / total, "identifiable": True,
            "n": total}
