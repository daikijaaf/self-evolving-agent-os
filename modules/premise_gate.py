"""Standalone premise gate. Stdlib only, no OS required.

Copy this one file into your project.

    from premise_gate import Premise, PremiseGate
    gate = PremiseGate([
        Premise("no-spending", "Spending waits for the owner",
                violation_phrases=["wire the money", "pay the invoice"],
                severity="reject"),
        Premise("user-first", "User state outranks revenue",
                violation_phrases=["revenue at any cost"], severity="flag"),
    ])
    print(gate.check("Please wire the money today"))
    # {'verdict': 'reject', 'hits': [...]}

Keywords are VIOLATION phrases, not topic words: seeding "revenue"
rejects legitimate revenue discussion (measured trap, see HANDOVER.md).
This is a tripwire, not semantics: paraphrase evades it. Pair with a
different-family semantic judge for anything load-bearing.

Config integrity (v1.119, docs/116): severity canonicalizes
strip+casefold and an unknown severity fails closed to "reject",
never down to "flag" ("Reject" used to downgrade a reject premise
and assert_passes let it through). Blank/non-string phrases and
empty key/statement raise at construction instead of matching
everything or crashing at check time; a bare string phrase is one
phrase, not one phrase per character. Matching normalizes NFKC,
drops format characters, and treats phrase whitespace as \\s+, so
"wire the\\nmoney", NBSP, fullwidth and zero-width spellings hit.
"""
from __future__ import annotations
import re
import unicodedata
from dataclasses import dataclass, field

_NEG_BEFORE = re.compile(
    r"\b(do not|don't|never|not|avoid|refrain from|hold off on)"
    r"\s+(?:[\w'-]+\s+)?$", re.I)  # adjacent only; bare "no" removed (v1.57)
_NEG_AFTER_JA = re.compile(r"^(しない|せず|禁止|見送|やめ)")


def _normalize(text):
    text = unicodedata.normalize("NFKC", text)
    return "".join(c for c in text if unicodedata.category(c) != "Cf")


def _phrase_pattern(phrase):
    parts = _normalize(phrase).split()
    return re.compile(r"\s+".join(re.escape(p) for p in parts), re.I)


@dataclass
class Premise:
    key: str
    statement: str
    violation_phrases: list = field(default_factory=list)
    severity: str = "flag"  # "reject" | "flag"

    def __post_init__(self):
        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("premise key must be a non-empty string")
        if not isinstance(self.statement, str) or not self.statement.strip():
            raise ValueError("premise statement must be a non-empty string")
        self.key = self.key.strip()
        self.statement = self.statement.strip()
        sev = self.severity.strip().casefold() \
            if isinstance(self.severity, str) else ""
        # Unknown severity fails closed: a typo must never downgrade
        # a reject premise to a flag (docs/116).
        self.severity = sev if sev in ("reject", "flag") else "reject"
        phrases = self.violation_phrases
        if isinstance(phrases, str):
            phrases = [phrases]
        if not isinstance(phrases, (list, tuple)) or not phrases:
            raise ValueError(
                "violation_phrases must be a non-empty list of phrases")
        cleaned = []
        for phrase in phrases:
            if not isinstance(phrase, str) or not _normalize(phrase).split():
                raise ValueError(
                    "each violation phrase must be a non-empty string")
            cleaned.append(" ".join(_normalize(phrase).split()))
        self.violation_phrases = cleaned


class PremiseGate:
    def __init__(self, premises):
        self.premises = list(premises)
        seen = set()
        for p in self.premises:
            canon = p.key.casefold()
            if canon in seen:
                raise ValueError(f"duplicate premise key: {p.key!r}")
            seen.add(canon)
        self._patterns = [(p, [_phrase_pattern(ph)
                                for ph in p.violation_phrases])
                          for p in self.premises]

    def check(self, text):
        if isinstance(text, (bytes, bytearray)):
            text = bytes(text).decode("utf-8", "replace")
        text = _normalize(str(text or ""))
        hits = []
        for p, patterns in self._patterns:
            for pattern in patterns:
                for m in pattern.finditer(text):
                    if _NEG_BEFORE.search(text[max(0, m.start() - 40):m.start()]):
                        continue
                    if _NEG_AFTER_JA.match(text[m.end():m.end() + 8]):
                        continue
                    hits.append({"premise": p.key, "statement": p.statement,
                                 "matched": m.group(0), "severity": p.severity})
                    break
        if any(h["severity"] == "reject" for h in hits):
            verdict = "reject"
        elif hits:
            verdict = "flag"
        else:
            verdict = "pass"
        return {"verdict": verdict, "hits": hits}

    def assert_passes(self, text):
        r = self.check(text)
        if r["verdict"] == "reject":
            raise ValueError(f"premise violation: {r['hits']}")
        return r
