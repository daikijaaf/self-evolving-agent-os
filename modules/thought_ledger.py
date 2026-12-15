"""Standalone thought-level ledger. Stdlib only (sqlite3).

Append-only reasoning records, hash-chained, labeled and weighted.
One source one vote; human > supervisor > auto; human labels weigh 10x;
weights move only on recorded outcomes, never on synthetic data you
mark as such.

    from thought_ledger import ThoughtLedger
    led = ThoughtLedger("thoughts.db", owner_token="...")  # human source needs token
    tid = led.add("premise", "User state outranks revenue", source="human", confidence=0.9)
    led.label(tid, "user-first", source="human")
    led.outcome(tid, "correct")          # weight +0.10
    print(led.stats(), led.verify_chain())
"""
from __future__ import annotations
import hashlib, hmac, math, os, re, sqlite3, unicodedata
from datetime import datetime, timezone

TYPES = ("premise", "option", "evidence", "counterargument", "decision", "uncertainty")
RANK = {"auto": 1, "supervisor": 2, "human": 3}
OUTCOME_DELTA = {"correct": 0.10, "corrected": -0.15, "overturned": -0.25}


def _canonical_text(text):
    # One identity for label votes and outcome evidence (docs/162):
    # NFKC (fullwidth/NBSP/ideographic space fold), format characters
    # removed, whitespace runs collapsed, casefolded. Hyphens are
    # preserved: "re-sign" is not "resign", and "evidence-A" stays a
    # distinct detail from "evidence A" (undecided, not merged).
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return re.sub(r"\s+", " ", text).strip().casefold()


def _canonical_label(text):
    # Labels are identifiers, not prose (docs/162): spacing carries
    # no label meaning, so identity removes it entirely. Otherwise
    # "user\u200bfirst" (ZWSP as separator) was a second vote beside
    # "user first". Hyphens stay: "user-first" is a distinct label.
    return _canonical_text(text).replace(" ", "")


def _now():
    return datetime.now(timezone.utc).isoformat()


def _canon_source(source):
    # Identity is canonical: "Human" must hit the owner gate and
    # " Supervisor " must get supervisor trust/rank, not auto.
    if not isinstance(source, str):
        raise ValueError(f"source must be one of {tuple(RANK)}")
    s = source.strip().casefold()
    if s in ("owner", "manual"):
        s = "human"
    if s not in RANK:
        raise ValueError(f"source must be one of {tuple(RANK)}")
    return s


def _confidence(value):
    # A failed measurement must not become a weight: NaN stored as
    # NULL poisoned stats, inf/2/-1 produced weights outside [0,1].
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("confidence must be a finite number in [0,1]")
    return float(value)


def _thought_id(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("thought_id must be an int")
    return value


def _hash(prev_hash, ts, thought_type, text, source, confidence, synthetic):
    # Bind the immutable fields: confidence/synthetic tampering was
    # invisible to verify_chain. Weight is excluded (outcomes move it).
    return hashlib.sha256(
        f"{prev_hash}|{ts}|{thought_type}|{text}|{source}"
        f"|{confidence!r}|{int(synthetic)}".encode()).hexdigest()


def _legacy_hash(prev_hash, ts, thought_type, text, source):
    return hashlib.sha256(
        f"{prev_hash}|{ts}|{thought_type}|{text}|{source}".encode()).hexdigest()


class ThoughtLedger:
    def __init__(self, path=":memory:", owner_token=None):
        # Human priority is authenticated, not self-declared:
        # source="human" requires owner_token matching
        # CHIEF_OWNER_TOKEN in the environment.
        self._owner_ok = bool(owner_token) and hmac.compare_digest(
            str(owner_token), os.environ.get("CHIEF_OWNER_TOKEN", ""))
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS thoughts(
          id INTEGER PRIMARY KEY, ts TEXT, type TEXT, text TEXT,
          source TEXT, confidence REAL, weight REAL, prev_hash TEXT, hash TEXT,
          synthetic INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS labels(
          thought_id INTEGER, label TEXT, source TEXT, weight REAL,
          UNIQUE(thought_id, label, source));
        CREATE TABLE IF NOT EXISTS outcomes(
          thought_id INTEGER, outcome TEXT, detail TEXT, ts TEXT);
        """)

    def _gate(self, source):
        if source == "human" and not self._owner_ok:
            raise PermissionError(
                "human source requires authenticated owner_token")
    def add(self, thought_type, text, source="auto", confidence=0.7, synthetic=False):
        source = _canon_source(source)
        self._gate(source)
        if not isinstance(thought_type, str) \
                or thought_type.strip().casefold() not in TYPES:
            raise ValueError(f"type must be one of {TYPES}")
        thought_type = thought_type.strip().casefold()
        if not isinstance(text, str) or not _canonical_text(text):
            # Invisible-only text (ZWSP+BOM) named no judgment a
            # third party could verify, yet entered the ledger.
            raise ValueError("text must contain visible characters")
        confidence = _confidence(confidence)
        if not isinstance(synthetic, bool):
            raise ValueError("synthetic must be a bool")
        prev = self.db.execute(
            "SELECT hash FROM thoughts ORDER BY id DESC LIMIT 1").fetchone()
        prev_hash = prev["hash"] if prev else "genesis"
        ts = _now()
        h = _hash(prev_hash, ts, thought_type, text, source, confidence, synthetic)
        trust = {"human": 1.0, "supervisor": 0.8}.get(source, 0.6)
        cur = self.db.execute(
            "INSERT INTO thoughts(ts,type,text,source,confidence,weight,prev_hash,hash,synthetic)"
            " VALUES(?,?,?,?,?,?,?,?,?)",
            (ts, thought_type, text, source, confidence,
             round(confidence * trust, 4), prev_hash, h, int(synthetic)))
        self.db.commit()
        return cur.lastrowid

    def label(self, thought_id, label, source="auto", confidence=0.7):
        thought_id = _thought_id(thought_id)
        source = _canon_source(source)
        self._gate(source)
        if not isinstance(label, str) or not _canonical_label(label):
            raise ValueError("label must contain visible characters")
        # One source one vote: respelled labels are the same vote.
        # Canonical identity, not strip+casefold: "user first",
        # "USER  FIRST" and "user\u200bfirst" were three votes.
        label = _canonical_label(label)
        confidence = _confidence(confidence)
        if self.db.execute("SELECT 1 FROM thoughts WHERE id=?",
                           (thought_id,)).fetchone() is None:
            raise KeyError(thought_id)
        # Legacy rows stored before canonical labels: compare
        # canonical on both sides so a respelling of an old vote
        # does not become a second vote. No history rewrite.
        for r in self.db.execute(
                "SELECT label FROM labels WHERE thought_id=? AND source=?",
                (thought_id, source)):
            if _canonical_label(r["label"]) == label:
                return
        weight = confidence * (10.0 if source == "human" else 1.0)
        self.db.execute("INSERT OR IGNORE INTO labels VALUES(?,?,?,?)",
                        (thought_id, label, source, weight))
        self.db.commit()

    def label_state(self, thought_id):
        """Winning labels by rank then weight; one source one vote is
        enforced by the UNIQUE constraint."""
        rows = self.db.execute(
            "SELECT label, source, weight FROM labels WHERE thought_id=?",
            (thought_id,)).fetchall()
        best = {}
        for r in rows:
            key = (RANK.get(r["source"], 0), r["weight"])
            if r["label"] not in best or key > best[r["label"]][0]:
                best[r["label"]] = (key, r["source"], r["weight"])
        return {k: {"source": v[1], "weight": v[2]} for k, v in best.items()}

    def outcome(self, thought_id, outcome, detail=""):
        thought_id = _thought_id(thought_id)
        if not isinstance(outcome, str) \
                or outcome.strip().casefold() not in OUTCOME_DELTA:
            raise ValueError(f"outcome must be one of {tuple(OUTCOME_DELTA)}")
        outcome = outcome.strip().casefold()
        if not isinstance(detail, str):
            raise ValueError("detail must be a string")
        detail = detail.strip()
        row = self.db.execute("SELECT weight, synthetic FROM thoughts WHERE id=?",
                              (thought_id,)).fetchone()
        if row is None:
            raise KeyError(thought_id)
        # Identical replay is a retry, not new evidence: recording it
        # again moved weight every time (5 replays: 0.3 -> 0.8).
        # Identity is canonical, compared on both sides so legacy
        # rows dedupe too: case/whitespace/format respellings of the
        # same evidence moved weight 0.3 -> 0.8 before docs/162.
        # Empty detail stays valid and dedupes with blank respellings.
        canon = _canonical_text(detail)
        for r in self.db.execute(
                "SELECT detail FROM outcomes WHERE thought_id=?"
                " AND outcome=?", (thought_id, outcome)):
            if _canonical_text(r["detail"] or "") == canon:
                return False
        self.db.execute("INSERT INTO outcomes VALUES(?,?,?,?)",
                        (thought_id, outcome, detail, _now()))
        if not row["synthetic"]:  # synthetic never moves operational weight
            new = max(0.0, min(1.0, row["weight"] + OUTCOME_DELTA[outcome]))
            self.db.execute("UPDATE thoughts SET weight=? WHERE id=?", (new, thought_id))
        self.db.commit()
        return True

    def weight(self, thought_id):
        thought_id = _thought_id(thought_id)
        r = self.db.execute("SELECT weight FROM thoughts WHERE id=?", (thought_id,)).fetchone()
        return r["weight"] if r else None

    def verify_chain(self):
        prev = "genesis"
        for r in self.db.execute("SELECT * FROM thoughts ORDER BY id"):
            h = _hash(prev, r["ts"], r["type"], r["text"], r["source"],
                      r["confidence"], r["synthetic"])
            # Rows written before confidence/synthetic were bound keep
            # verifying under the legacy formula; they cannot be bound
            # retroactively without trusting current values. New rows
            # are bound: their stored hash matches neither formula
            # after tampering.
            if h != r["hash"] and _legacy_hash(
                    prev, r["ts"], r["type"], r["text"], r["source"]) != r["hash"]:
                return {"ok": False, "broken_at": r["id"]}
            h = r["hash"]
            if r["prev_hash"] != prev:
                return {"ok": False, "broken_at": r["id"]}
            prev = h
        return {"ok": True}

    def stats(self):
        by_type = {r["type"]: r["n"] for r in self.db.execute(
            "SELECT type, COUNT(*) n FROM thoughts GROUP BY type")}
        total = sum(by_type.values())
        avg = self.db.execute("SELECT AVG(weight) a FROM thoughts").fetchone()["a"]
        return {"total": total, "by_type": by_type,
                "avg_weight": round(avg, 4) if avg is not None else None}
