"""SQLite persistence + scale layer for user_model. Stdlib only, synthetic-safe.

    from user_model_store import UserModelStore, attribute_registry, calibrate
    store = UserModelStore("user_model.db")
    store.seed_registry()                 # 750 categorized attribute slots
    store.ingest_batch(rows)              # one transaction, executemany
    store.state("u1", "yearly")           # threshold-withheld, like UserModel
    store.associations(min_support=3)     # candidates, never laws
    calibrate([(0.92, True), (0.64, False)])  # bins, ECE, Brier

Same hard rules as user_model: confidence in [0,1], below-threshold values
withheld, windows separate, owner correction wins, sensitive attributes
refused, unobserved is unmeasured. No private data ships in this module;
the synthetic generator is seeded and labelled synthetic.

Integrity (v1.166, docs/164): the store follows the parent module's
contracts instead of looser copies. Source canonicalizes through
_canon like user_model.observe, so an owner row arriving as "Owner"
keeps owner protection instead of being system-overwritable; note
and rationale must be strings ("" allowed, the default); now must
be a finite non-bool number in state/effective/associations
(NaN/-inf read as zero age, immortal confidence); support,
auto_activate_support and generate min_support are non-bool ints
in range (int("99") manufactured support, auto_activate=-1
activated every proposal); associations validates window and
limit like state validates window; whys refuses a bare string
(per-character WHY tokens); self-merge/self-link compare canonical
forms and link cycles refuse; ingest_batch refuses str/bytes/dict
and non-dict rows with ValueError, tuple/generator rows still work.

Integrity (v1.167, docs/165): the docs/164 residuals close. why_patterns
min_support is a non-bool int >= 2 (0/-1/True returned a single-trace why
as a "pattern", NaN silently returned []); generate_candidates limit is
a non-bool int >= 1 (0/-1/NaN silently generated nothing, str/None
crashed mid-cycle); calibrate bins is capped at 1000 (bins=10**6 built
1,000,000 bin dicts, 3.13s for one pair) and pairs shape errors raise
ValueError like the rest of the module, generator pairs still work.
"""
from __future__ import annotations
import json, math, os, random, sqlite3, time
from user_model import (HALF_LIFE, LAYERS, STATEMENT_THRESHOLD, WINDOWS,
                        _SENSITIVE, _canon, _finite_unit)

def _valid_now(now):
    """now=None means current time; anything else must be a finite
    non-bool number. NaN/-inf made max(0.0, now-ts) read zero age,
    so stated confidence never decayed (docs/164)."""
    if now is None:
        return time.time()
    if isinstance(now, bool) or not isinstance(now, (int, float)) \
            or not math.isfinite(float(now)):
        raise ValueError(f"now must be a finite number, got {now!r}")
    return float(now)


def _valid_count(value, name, lo):
    if isinstance(value, bool) or not isinstance(value, int) or value < lo:
        raise ValueError(f"{name} must be an int >= {lo}, got {value!r}")
    return value


# 25 categories x 30 slots = 750. Slots are schema capacity, not evidence:
# an empty slot is unmeasured, never a claim about a person.
CATEGORIES = (
    "price", "size_fit", "style", "brand", "category_affinity", "colour",
    "material", "season", "occasion", "channel", "device", "time_of_day",
    "location_context", "household", "budget_cycle", "promotion_response",
    "delivery", "returns", "quality_signal", "novelty", "social_proof",
    "content_taste", "media_format", "language_register", "trust_signal",
)
SLOTS_PER_CATEGORY = 30
REGISTRY_SIZE = len(CATEGORIES) * SLOTS_PER_CATEGORY  # 750


def attribute_registry():
    """Deterministic 750-slot schema: (slot, category, name, layer)."""
    out = []
    slot = 0
    for cat in CATEGORIES:
        for i in range(SLOTS_PER_CATEGORY):
            layer = LAYERS[slot % len(LAYERS)]
            out.append({"slot": slot, "category": cat,
                        "name": f"{cat}_{i:02d}", "layer": layer})
            slot += 1
    assert len(out) == REGISTRY_SIZE == 750
    assert len({r["name"] for r in out}) == 750
    return out


_SCHEMA = """
CREATE TABLE IF NOT EXISTS registry(
  slot INTEGER PRIMARY KEY, category TEXT NOT NULL,
  name TEXT NOT NULL UNIQUE, layer TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'active',
  merged_into TEXT, rationale TEXT NOT NULL DEFAULT '',
  support INTEGER NOT NULL DEFAULT 0, created_ts REAL NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS observations(
  user TEXT NOT NULL, attribute TEXT NOT NULL, window TEXT NOT NULL,
  value_json TEXT NOT NULL, confidence REAL NOT NULL, layer TEXT NOT NULL,
  source TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', ts REAL NOT NULL,
  evidence INTEGER NOT NULL DEFAULT 1,
  PRIMARY KEY(user, attribute, window));
CREATE INDEX IF NOT EXISTS idx_obs_user_window ON observations(user, window);
CREATE INDEX IF NOT EXISTS idx_obs_attr ON observations(attribute, window);
CREATE TABLE IF NOT EXISTS aliases(alias TEXT PRIMARY KEY, user TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS traces(
  id INTEGER PRIMARY KEY AUTOINCREMENT, user TEXT NOT NULL,
  whys_json TEXT NOT NULL, transaction_text TEXT NOT NULL, ts REAL NOT NULL);
CREATE INDEX IF NOT EXISTS idx_traces_user ON traces(user);
"""


class UserModelStore:
    def __init__(self, path=":memory:", threshold=STATEMENT_THRESHOLD):
        self.threshold = _finite_unit(threshold, "threshold")
        self.path = path
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=NORMAL")
        self.db.executescript(_SCHEMA)
        # migrate pre-lifecycle registry tables in place
        cols = {r[1] for r in self.db.execute("PRAGMA table_info(registry)")}
        for col, ddl in (("status", "TEXT NOT NULL DEFAULT 'active'"),
                         ("merged_into", "TEXT"),
                         ("rationale", "TEXT NOT NULL DEFAULT ''"),
                         ("support", "INTEGER NOT NULL DEFAULT 0"),
                         ("created_ts", "REAL NOT NULL DEFAULT 0")):
            if col not in cols:
                self.db.execute(f"ALTER TABLE registry ADD COLUMN {col} {ddl}")
        self.db.commit()

    def close(self):
        self.db.close()

    def seed_registry(self):
        rows = [(r["slot"], r["category"], r["name"], r["layer"])
                for r in attribute_registry()]
        with self.db:
            self.db.executemany(
                "INSERT OR IGNORE INTO registry(slot,category,name,layer) "
                "VALUES (?,?,?,?)", rows)
        return self.db.execute("SELECT COUNT(*) FROM registry").fetchone()[0]

    # --- attribute lifecycle: 750 is the initial base, never a cap ---
    def propose_attribute(self, name, category, *, layer="user_features",
                          rationale="", support=0):
        """Register a candidate attribute beyond the base. No upper limit."""
        name, category = _canon(name), _canon(category)
        if not isinstance(rationale, str):
            raise ValueError("rationale must be a string")
        support = _valid_count(support, "support", 0)
        if name in _SENSITIVE:
            raise ValueError(f"sensitive attribute refused: {name}")
        if layer not in LAYERS:
            raise ValueError(f"unknown layer: {layer!r}")
        existing = self.db.execute(
            "SELECT status FROM registry WHERE name=?", (name,)).fetchone()
        if existing:
            return {"name": name, "status": existing[0], "created": False}
        with self.db:
            cur = self.db.execute(
                "INSERT INTO registry(category,name,layer,status,rationale,"
                "support,created_ts) VALUES (?,?,?,'proposed',?,?,?)",
                (category, name, layer, rationale, support, time.time()))
        return {"name": name, "status": "proposed", "created": True,
                "slot": cur.lastrowid}

    def _set_status(self, name, status, merged_into=None):
        name = _canon(name)
        with self.db:
            cur = self.db.execute(
                "UPDATE registry SET status=?, merged_into=? WHERE name=?",
                (status, merged_into, name))
        if cur.rowcount == 0:
            raise ValueError(f"unknown attribute: {name}")
        return {"name": name, "status": status, "merged_into": merged_into}

    def activate_attribute(self, name):
        return self._set_status(name, "active")

    def deprecate_attribute(self, name):
        """Retire an attribute; observations stay, new writes still allowed
        only via explicit observe (history is never deleted)."""
        return self._set_status(name, "deprecated")

    def merge_attribute(self, name, into):
        """Fold one attribute into another; reads resolve to the target."""
        into = _canon(into)
        if _canon(name) == into:
            raise ValueError("cannot merge attribute into itself")
        if self.db.execute("SELECT 1 FROM registry WHERE name=?",
                           (into,)).fetchone() is None:
            raise ValueError(f"unknown merge target: {into}")
        return self._set_status(name, "merged", merged_into=into)

    def resolve_attribute(self, name):
        name, seen = _canon(name), set()
        while name not in seen:
            seen.add(name)
            row = self.db.execute(
                "SELECT status, merged_into FROM registry WHERE name=?",
                (name,)).fetchone()
            if row is None or row[0] != "merged" or not row[1]:
                return name
            name = row[1]
        return name

    def registry_counts(self):
        out = {}
        for status, n in self.db.execute(
                "SELECT status, COUNT(*) FROM registry GROUP BY status"):
            out[status] = n
        out["total"] = sum(out.values())
        out["base"] = REGISTRY_SIZE
        return out

    def generate_candidates(self, *, min_support=3, limit=50):
        """Evolution-cycle candidate generation. Sources, all measured:
        (1) observed attributes missing from the registry,
        (2) recurring WHY tokens in decision traces not yet attributes,
        (3) categories whose active slots are mostly observed (saturated),
            proposing the next slot in that category.
        Returns proposals created (status=proposed, awaiting activation)."""
        min_support = _valid_count(min_support, "min_support", 1)
        limit = _valid_count(limit, "limit", 1)
        created = []
        known = {r[0] for r in self.db.execute("SELECT name FROM registry")}
        for attr, users in self.db.execute(
                "SELECT attribute, COUNT(DISTINCT user) FROM observations "
                "GROUP BY attribute HAVING COUNT(DISTINCT user) >= ? "
                "ORDER BY 2 DESC", (min_support,)):
            if attr not in known and len(created) < limit:
                created.append(self.propose_attribute(
                    attr, "emergent", rationale="observed_unregistered",
                    support=users))
        why_counts = {}
        for (whys_json,) in self.db.execute("SELECT whys_json FROM traces"):
            for why in set(json.loads(whys_json)):
                why_counts[why] = why_counts.get(why, 0) + 1
        for why, n in sorted(why_counts.items(), key=lambda kv: -kv[1]):
            if n < min_support or len(created) >= limit:
                continue
            try:
                cand = _canon(f"why_{why}")
            except ValueError:
                continue
            if cand not in known:
                created.append(self.propose_attribute(
                    cand, "decision_why", rationale="recurring_trace_why",
                    support=n))
        observed = {r[0] for r in self.db.execute(
            "SELECT DISTINCT attribute FROM observations")}
        for cat in CATEGORIES:
            active = [r[0] for r in self.db.execute(
                "SELECT name FROM registry WHERE category=? AND "
                "status='active'", (cat,))]
            if active and len(created) < limit:
                saturation = sum(1 for a in active if a in observed) / len(active)
                if saturation >= 0.9:
                    nxt = f"{cat}_{len(active):02d}_ext"
                    if nxt not in known:
                        created.append(self.propose_attribute(
                            nxt, cat, rationale=f"category_saturated_{saturation:.2f}",
                            support=int(saturation * len(active))))
        return [c for c in created if c["created"]]

    def evolve_registry(self, *, min_support=3, auto_activate_support=None):
        """One evolution cycle: generate candidates, optionally activate
        those whose measured support clears the given floor."""
        if auto_activate_support is not None:
            auto_activate_support = _valid_count(
                auto_activate_support, "auto_activate_support", 0)
        candidates = self.generate_candidates(min_support=min_support)
        activated = []
        if auto_activate_support is not None:
            for name, support in self.db.execute(
                    "SELECT name, support FROM registry "
                    "WHERE status='proposed' AND support >= ?",
                    (auto_activate_support,)):
                self.activate_attribute(name)
                activated.append(name)
        return {"proposed": candidates, "activated": activated,
                "registry": self.registry_counts()}

    def link_identity(self, user, alias):
        user, alias = _canon(user), _canon(alias)
        if user == alias:
            raise ValueError("cannot link identity to itself")
        # A cycle makes identity resolution arbitrary (which member
        # _user lands on depends on entry point; the seen-set guard
        # prevents looping, not arbitrariness), so refuse creating
        # one. Parent user_model.link_identity does not refuse;
        # this divergence is deliberate (docs/164).
        if self._user(user) == alias:
            raise ValueError("link would create identity cycle")
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO aliases VALUES (?,?)",
                            (alias, user))

    def _user(self, user):
        u, seen = _canon(user), set()
        while u not in seen:
            seen.add(u)
            row = self.db.execute(
                "SELECT user FROM aliases WHERE alias=?", (u,)).fetchone()
            if row is None:
                return u
            u = row[0]
        return u

    @staticmethod
    def _row_tuple(r, now):
        attr = _canon(r["attribute"])
        if attr in _SENSITIVE:
            raise ValueError(f"sensitive attribute refused: {attr}")
        window = r.get("window", "yearly")
        layer = r.get("layer", "user_features")
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        if layer not in LAYERS:
            raise ValueError(f"unknown layer: {layer!r}")
        value = r["value"]
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("value must not be blank")
        ts = r.get("ts", now)
        if isinstance(ts, bool) or not isinstance(ts, (int, float)) \
                or not math.isfinite(float(ts)) or float(ts) > now:
            raise ValueError("ts must be a finite past timestamp")
        # Source identity canonicalizes like user_model.observe:
        # an owner row stored as "Owner" was system-overwritable
        # because the SQL guard compares exact 'owner' (docs/164).
        source = _canon(r.get("source", "system"))
        note = r.get("note", "")
        if not isinstance(note, str):
            raise ValueError("note must be a string")
        return (_canon(r["user"]), attr, window, json.dumps(value),
                _finite_unit(r["confidence"], "confidence"), layer,
                source, note, float(ts))

    def ingest_batch(self, rows):
        """One transaction. Owner rows are never overwritten by system rows."""
        if isinstance(rows, (str, bytes, dict)):
            raise ValueError(
                "ingest_batch requires an iterable of dicts, "
                "not str/bytes/single dict")
        try:
            rows = list(rows)
        except TypeError:
            raise ValueError(
                "ingest_batch requires an iterable of dicts") from None
        for r in rows:
            if not isinstance(r, dict):
                raise ValueError("each ingest row must be a dict")
        now = time.time()
        tuples = [self._row_tuple(r, now) for r in rows]  # validate all first
        sql = """INSERT INTO observations
          (user,attribute,window,value_json,confidence,layer,source,note,ts)
          VALUES (?,?,?,?,?,?,?,?,?)
          ON CONFLICT(user,attribute,window) DO UPDATE SET
            value_json=excluded.value_json, confidence=excluded.confidence,
            layer=excluded.layer, source=excluded.source,
            note=excluded.note, ts=excluded.ts,
            evidence=observations.evidence+1
          WHERE excluded.source='owner' OR observations.source!='owner'"""
        with self.db:
            self.db.executemany(sql, tuples)
        return len(tuples)

    def observe(self, user, attribute, value, **kw):
        return self.ingest_batch(
            [dict(user=user, attribute=attribute, value=value, **kw)])

    def correct(self, user, attribute, value, *, window="yearly", note=""):
        return self.observe(user, attribute, value, confidence=1.0,
                            window=window, layer="memory_profile",
                            source="owner", note=note)

    @staticmethod
    def _decayed(conf, window, ts, now):
        return conf * 0.5 ** (max(0.0, now - ts) / HALF_LIFE[window])

    def state(self, user, window="yearly", *, now=None):
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        now = _valid_now(now)
        u = self._user(user)
        stated, withheld = {}, []
        for rec in self.db.execute(
                "SELECT * FROM observations WHERE user=? AND window=? "
                "ORDER BY attribute", (u, window)):
            conf = self._decayed(rec["confidence"], window, rec["ts"], now)
            if conf >= self.threshold:
                stated[rec["attribute"]] = {
                    "value": json.loads(rec["value_json"]),
                    "confidence": round(conf, 4), "layer": rec["layer"],
                    "source": rec["source"], "evidence": rec["evidence"]}
            else:
                withheld.append(rec["attribute"])
        return {"user": u, "window": window, "stated": stated,
                "below_threshold": withheld}

    def effective(self, user, attribute, *, now=None):
        now = _valid_now(now)
        u, attr = self._user(user), _canon(attribute)
        for window in ("session", "event", "yearly"):
            rec = self.db.execute(
                "SELECT * FROM observations WHERE user=? AND attribute=? "
                "AND window=?", (u, attr, window)).fetchone()
            if rec is None:
                continue
            conf = self._decayed(rec["confidence"], window, rec["ts"], now)
            if conf >= self.threshold:
                return {"value": json.loads(rec["value_json"]),
                        "window": window, "confidence": round(conf, 4),
                        "note": rec["note"]}
        return {"value": None, "window": None, "confidence": 0.0,
                "status": "unmeasured"}

    def add_traces_batch(self, traces):
        now = time.time()
        rows = []
        for t in traces:
            if isinstance(t["whys"], (str, bytes)):
                raise ValueError(
                    "whys must be a sequence of strings, not a string")
            try:
                raw_whys = list(t["whys"])
            except TypeError:
                raise ValueError(
                    "whys must be a sequence of strings") from None
            whys = [w.strip() for w in raw_whys
                    if isinstance(w, str) and w.strip()]
            if not whys or len(whys) != len(raw_whys):
                raise ValueError("every WHY must be non-blank text")
            if not isinstance(t["transaction"], str) \
                    or not t["transaction"].strip():
                raise ValueError("transaction must be non-blank text")
            rows.append((_canon(t["user"]), json.dumps(whys),
                         t["transaction"].strip(), now))
        with self.db:
            self.db.executemany(
                "INSERT INTO traces(user,whys_json,transaction_text,ts) "
                "VALUES (?,?,?,?)", rows)
        return len(rows)

    def why_patterns(self, user, *, min_support=2):
        min_support = _valid_count(min_support, "min_support", 2)
        counts = {}
        for (whys_json,) in self.db.execute(
                "SELECT whys_json FROM traces WHERE user=?",
                (self._user(user),)):
            for why in set(json.loads(whys_json)):
                counts[why] = counts.get(why, 0) + 1
        return [{"why": w, "support": n} for w, n in
                sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
                if n >= min_support]

    def associations(self, window="yearly", *, min_support=3, now=None,
                     limit=None):
        """Co-stated attribute=value pairs, distinct-user support gated.

        Inverted index over stated items; pair counting is per user over
        that user's stated set only. Candidates, never laws.
        """
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        if isinstance(min_support, bool) or not isinstance(min_support, int) \
                or min_support < 2:
            raise ValueError("min_support must be an int >= 2")
        if limit is not None:
            limit = _valid_count(limit, "limit", 1)
        now = _valid_now(now)
        by_user = {}
        for rec in self.db.execute(
                "SELECT user,attribute,value_json,confidence,ts "
                "FROM observations WHERE window=?", (window,)):
            conf = self._decayed(rec["confidence"], window, rec["ts"], now)
            if conf >= self.threshold:
                item = (rec["attribute"],
                        repr(json.loads(rec["value_json"])))
                by_user.setdefault(rec["user"], []).append(item)
        # prune: an item stated by fewer than min_support users can never
        # reach the pair floor, so it never enters pair counting
        item_users = {}
        for u, items in by_user.items():
            for item in set(items):
                item_users.setdefault(item, set()).add(u)
        frequent = {item for item, users in item_users.items()
                    if len(users) >= min_support}
        pair_counts = {}  # distinct users: each user counted once per pair
        for u, items in by_user.items():
            items = sorted(set(items) & frequent)
            for i in range(len(items)):
                ai = items[i]
                for j in range(i + 1, len(items)):
                    key = (ai, items[j])
                    pair_counts[key] = pair_counts.get(key, 0) + 1
        out = [{"pair": [list(a), list(b)], "support_users": n,
                "status": "candidate"}
               for (a, b), n in pair_counts.items()
               if n >= min_support]
        out.sort(key=lambda d: (-d["support_users"], d["pair"]))
        return out[:limit] if limit is not None else out

    def counts(self):
        q = lambda s: self.db.execute(s).fetchone()[0]
        return {"registry": q("SELECT COUNT(*) FROM registry"),
                "observations": q("SELECT COUNT(*) FROM observations"),
                "users": q("SELECT COUNT(DISTINCT user) FROM observations"),
                "traces": q("SELECT COUNT(*) FROM traces")}


def calibrate(pairs, bins=10):
    """Confidence bins vs observed accuracy. pairs: (confidence, correct).

    Returns per-bin n / mean confidence / accuracy, ECE and Brier score.
    Empty bins report n=0 and accuracy None (unmeasured, not zero).
    """
    if isinstance(bins, bool) or not isinstance(bins, int) \
            or not 1 <= bins <= 1000:
        raise ValueError(f"bins must be an int in [1, 1000], got {bins!r}")
    buckets = [[] for _ in range(bins)]
    brier = 0.0
    n = 0
    try:
        iterator = iter(pairs)
    except TypeError:
        raise ValueError(
            "pairs must be iterable of (confidence, correct) pairs"
        ) from None
    for pair in iterator:
        try:
            conf, correct = pair
        except (TypeError, ValueError):
            raise ValueError(
                "pairs must be iterable of (confidence, correct) pairs"
            ) from None
        c = _finite_unit(conf, "confidence")
        if not isinstance(correct, bool):
            raise ValueError("correct must be bool")
        buckets[min(bins - 1, int(c * bins))].append((c, correct))
        brier += (c - (1.0 if correct else 0.0)) ** 2
        n += 1
    if n == 0:
        return {"n": 0, "bins": [], "ece": None, "brier": None,
                "status": "unmeasured"}
    out, ece = [], 0.0
    for i, bucket in enumerate(buckets):
        if not bucket:
            out.append({"bin": [round(i / bins, 4), round((i + 1) / bins, 4)],
                        "n": 0, "mean_confidence": None, "accuracy": None})
            continue
        mean_c = sum(c for c, _ in bucket) / len(bucket)
        acc = sum(1 for _, ok in bucket if ok) / len(bucket)
        ece += len(bucket) / n * abs(mean_c - acc)
        out.append({"bin": [round(i / bins, 4), round((i + 1) / bins, 4)],
                    "n": len(bucket), "mean_confidence": round(mean_c, 4),
                    "accuracy": round(acc, 4)})
    return {"n": n, "bins": out, "ece": round(ece, 4),
            "brier": round(brier / n, 4)}


def synthetic_rows(n_users=1000, attrs_per_user=100, seed=42):
    """Seeded synthetic observations over registry slots. Not real people.

    Values come from a small per-category vocabulary so co-occurrence
    structure exists; confidence is drawn so ~80% clears the threshold.
    """
    rng = random.Random(seed)
    registry = attribute_registry()
    vocab = {c: [f"{c}_v{k}" for k in range(6)] for c in CATEGORIES}
    now = time.time()
    rows = []
    # 10 archetypes, each sharing a 40-slot core with fixed values, so
    # cross-user co-occurrence structure exists to be found (or missed)
    archetype_core = []
    for a in range(10):
        core = rng.sample(registry, 40)
        archetype_core.append(
            [(r, vocab[r["category"]][a % 6]) for r in core])
    for u in range(n_users):
        core = archetype_core[u % 10]
        core_names = {r["name"] for r, _ in core}
        rest = [r for r in registry if r["name"] not in core_names]
        chosen = [(r, v) for r, v in core] + [
            (r, rng.choice(vocab[r["category"]]))
            for r in rng.sample(rest, max(0, attrs_per_user - len(core)))]
        for r, value in chosen[:attrs_per_user]:
            rows.append({
                "user": f"synthetic_user_{u:04d}",
                "attribute": r["name"],
                "value": value,
                "confidence": round(rng.betavariate(5, 2), 4),
                "window": "yearly", "layer": r["layer"],
                "source": "synthetic", "ts": now - rng.uniform(0, 86400)})
    return rows


def synthetic_calibration_pairs(n=10000, seed=42, overconfidence=0.0):
    """Synthetic (confidence, correct) with a known calibration defect."""
    rng = random.Random(seed)
    pairs = []
    for _ in range(n):
        true_p = rng.betavariate(5, 2)
        stated = min(1.0, true_p + overconfidence)
        pairs.append((round(stated, 4), rng.random() < true_p))
    return pairs


def benchmark(path, n_users=1000, attrs_per_user=100, traces_per_user=5,
              seed=42):
    """Measured scale run on synthetic data. Returns timings, never claims."""
    if os.path.exists(path):
        os.remove(path)
    store = UserModelStore(path)
    t0 = time.perf_counter()
    registry_n = store.seed_registry()
    t_registry = time.perf_counter() - t0

    rows = synthetic_rows(n_users, attrs_per_user, seed)
    t0 = time.perf_counter()
    ingested = store.ingest_batch(rows)
    t_ingest = time.perf_counter() - t0

    rng = random.Random(seed + 1)
    why_pool = [f"why_{k}" for k in range(40)]
    traces = [{"user": f"synthetic_user_{u:04d}",
               "whys": rng.sample(why_pool, 3),
               "transaction": f"synthetic_txn_{u}_{i}"}
              for u in range(n_users) for i in range(traces_per_user)]
    t0 = time.perf_counter()
    n_traces = store.add_traces_batch(traces)
    t_traces = time.perf_counter() - t0

    t0 = time.perf_counter()
    assoc = store.associations(min_support=10)
    t_assoc = time.perf_counter() - t0

    t0 = time.perf_counter()
    for u in range(0, n_users, 10):
        store.state(f"synthetic_user_{u:04d}")
    t_state100 = time.perf_counter() - t0

    t0 = time.perf_counter()
    evolution = store.evolve_registry(min_support=50,
                                      auto_activate_support=50)
    t_evolve = time.perf_counter() - t0

    cal = calibrate(synthetic_calibration_pairs(10000, seed))
    cal_over = calibrate(synthetic_calibration_pairs(
        10000, seed, overconfidence=0.15))
    counts = store.counts()
    store.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    store.close()
    return {
        "synthetic": True, "users": n_users,
        "attrs_per_user": attrs_per_user, "registry_slots": registry_n,
        "observations_ingested": ingested, "traces": n_traces,
        "counts": counts,
        "seconds": {"registry": round(t_registry, 4),
                    "ingest": round(t_ingest, 4),
                    "traces": round(t_traces, 4),
                    "associations": round(t_assoc, 4),
                    "state_x100": round(t_state100, 4),
                    "evolve_registry": round(t_evolve, 4)},
        "registry_after_evolution": evolution["registry"],
        "candidates_proposed": len(evolution["proposed"]),
        "candidates_activated": len(evolution["activated"]),
        "ingest_rows_per_sec": round(ingested / t_ingest) if t_ingest else None,
        "associations_min_support_10": len(assoc),
        "top_association_support": assoc[0]["support_users"] if assoc else 0,
        "db_bytes": os.path.getsize(path),
        "calibration_well": {"ece": cal["ece"], "brier": cal["brier"]},
        "calibration_overconfident_plus_0.15": {
            "ece": cal_over["ece"], "brier": cal_over["brier"]},
    }


if __name__ == "__main__":
    import sys
    print(json.dumps(benchmark(sys.argv[1] if len(sys.argv) > 1
                               else "/tmp/user_model_bench.db"),
                     indent=2, ensure_ascii=False))
