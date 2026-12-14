"""Evolution kernel: effectiveness over features, complexity down.

Strict definition (external review adopted): a change is evolution
only if an independent evaluator measures improvement on unknown
tasks; accumulation is not learning; self-evaluation is not
improvement; equal performance -> simpler/cheaper wins; regression
-> rollback. Deletion counts as evolution.
"""
import copy, hashlib, json, math, time, unicodedata

# --- Action capability envelope: tool metadata is static; an LLM
# self-declaring "reversible" cannot override it. Text scanning is
# only the fast path; routing is by tool+args schema.
TOOLS = {
 "send_message": {"reversibility":"IRREVERSIBLE","risk":"external_send"},
 "spend": {"reversibility":"IRREVERSIBLE","risk":"money"},
 "delete_data": {"reversibility":"IRREVERSIBLE","risk":"data_loss"},
 "change_permission": {"reversibility":"IRREVERSIBLE","risk":"authority"},
 "read": {"reversibility":"REVERSIBLE","risk":"none"},
 "draft": {"reversibility":"REVERSIBLE","risk":"none"},
}
def route_action(tool, args=None, llm_claims_reversible=None):
    meta = TOOLS.get(tool)
    if meta is None:
        return {"route":"owner_queue","reason":"unknown tool schema"}
    if meta["reversibility"] == "IRREVERSIBLE":
        return {"route":"owner_queue","reason":meta["risk"],
                "llm_claim_ignored": llm_claims_reversible is True}
    return {"route":"execute","reason":"reversible schema"}

# --- Independent adoption gate + rollback
def _finite_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)
def _canon_family(v):
    """Family identity, one definition (docs/126): NFKC, format
    chars stripped, casefolded. adopt() used strip/casefold only
    and pick_judge/answer_gate compared raw strings, so the
    same family respelled (" Claude ", fullwidth, zero-width)
    counted as an independent judge/critic. Alias families
    ("claude-2") still evade: undecided, as in docs/112."""
    if not isinstance(v, str):
        return None
    t = "".join(c for c in unicodedata.normalize("NFKC", v)
                if unicodedata.category(c) != "Cf").strip().casefold()
    return t or None
def adopt(before, after, evaluator_family, author_family,
          unknown_tasks=True, complexity_delta=0, cost_delta=0.0):
    """before/after: measured scores on frozen unknown-task holdout.

    Adoption is the Evolution claim, so invalid shapes must not
    reach it (docs/112): NaN compares False against both < and
    ==, so a failed measurement fell through to "improvement";
    inf, bool and string scores adopted too; "Claude " vs
    "claude" and an unnamed author counted as independent;
    unknown_tasks="no" is truthy; cost_delta=-inf made an equal
    score "cheaper". Unmeasured is reject, never adopt/rollback.
    Alias families ("claude-2") still evade: undecided, as in
    docs/109."""
    ev, au = _canon_family(evaluator_family), _canon_family(author_family)
    if not ev or not au or ev == au:
        return {"decision":"reject","reason":"evaluator not independent"}
    if unknown_tasks is not True:
        return {"decision":"reject","reason":"not unknown tasks"}
    if not all(_finite_number(v) for v in
               (before, after, complexity_delta, cost_delta)):
        return {"decision":"reject",
                "reason":"scores/deltas not finite measured numbers"}
    if after < before:
        return {"decision":"rollback","reason":"regression measured"}
    if after == before:
        if complexity_delta < 0 or cost_delta < 0:
            return {"decision":"adopt","reason":"equal, simpler/cheaper: deletion is evolution"}
        return {"decision":"reject","reason":"equal but not simpler"}
    return {"decision":"adopt","reason":"independent unknown-task improvement"}

def _state_hash(state):
    raw = json.dumps(state, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:16]
def snapshot(state):
    # Deep copy: the snapshot must not alias the live state, or
    # later mutation rewrites history under the old hash.
    frozen = copy.deepcopy(state)
    return {"hash":_state_hash(frozen), "state":frozen,
            "ts":time.time()}
def rollback(snap, current):
    """Verify before restoring (docs/126): a forged or mutated
    snapshot restored arbitrary state under a trusted hash.
    Hash mismatch is refused, never restored."""
    if not isinstance(snap, dict) or "state" not in snap \
            or snap.get("hash") != _state_hash(snap["state"]):
        raise ValueError("snapshot hash does not match state; "
                         "refusing rollback")
    return {"restored":copy.deepcopy(snap["state"]),
            "from_hash":snap["hash"],
            "discarded_hash":snapshot(current)["hash"]}

def benchmark_compare(before, after):
    """before/after dicts metric->value; higher better unless
    *_s/_cost/_tokens. Invalid or missing metrics are reported
    unmeasured (docs/126): inf after claimed improved, and a
    metric that vanished from `after` was silently dropped, so
    regression by omission read as all-improved."""
    if not isinstance(before, dict) or not isinstance(after, dict):
        raise ValueError("before/after must be metric dicts")
    out = {}
    for k in sorted(set(before) | set(after), key=repr):
        b, a = before.get(k), after.get(k)
        if not (_finite_number(b) and _finite_number(a)):
            out[k] = {"before":b,"after":a,"delta":None,
                      "improved":False,"status":"unmeasured"}
            continue
        lower = isinstance(k, str) and k.endswith(("_s","_cost","_tokens"))
        delta = a - b
        out[k] = {"before":b,"after":a,"delta":round(delta,4),
                  "improved": delta < 0 if lower else delta > 0,
                  "status":"measured"}
    return out

# --- Memory hygiene: dedupe, stale decay, contradiction surface
def memory_hygiene(records, now=None, stale_days=90):
    """Invalid measurement refuses (docs/126): a future ts
    amplified weight above its recorded value, NaN weight
    poisoned the kept set, stale_days<=0 inverted/crashed
    decay. Future age clamps to 0: no amplification."""
    if now is None:
        now = time.time()
    if not _finite_number(now) or not _finite_number(stale_days) \
            or stale_days <= 0:
        raise ValueError("now/stale_days must be finite, stale_days>0")
    seen={}; kept=[]; dup=stale=0; contra=[]
    by_key={}
    for r in records:
        if not isinstance(r, dict) or not isinstance(r.get("text"), str):
            raise ValueError("record text must be a string")
        ts, weight = r.get("ts", now), r.get("weight", 1.0)
        if not _finite_number(ts) or not _finite_number(weight) \
                or weight < 0:
            raise ValueError("record ts/weight must be finite, weight>=0")
        h = hashlib.sha256(r["text"].strip().lower().encode()).hexdigest()
        if h in seen: dup += 1; continue
        seen[h]=r
        age_d = max(0.0, (now - ts)/86400)
        r = dict(r, weight=round(weight*0.5**(age_d/stale_days),4))
        if age_d > stale_days: stale += 1
        kept.append(r)
        k = r.get("key")
        if k:
            if k in by_key and by_key[k]["text"] != r["text"]:
                contra.append({"key":k,"a":by_key[k]["text"],"b":r["text"]})
            by_key[k]=r
    return {"kept":kept,"duplicates_removed":dup,"stale_decayed":stale,
            "contradictions":contra}

# --- Japanese error classification: FP vs FN dominance first
JA_AMBIGUOUS = ["検討します","念のため共有","というわけではない","一応"]
def classify_ja_errors(cases):
    """cases: dicts text/predicted/actual (bool action-needed)."""
    for c in cases:
        # Exact bools only: predicted="no" is truthy and counted
        # as a false positive (docs/126).
        if not isinstance(c, dict) \
                or not isinstance(c.get("text"), str) \
                or not isinstance(c.get("predicted"), bool) \
                or not isinstance(c.get("actual"), bool):
            raise ValueError("case needs text str, predicted/actual bool")
    fp=[c for c in cases if c["predicted"] and not c["actual"]]
    fn=[c for c in cases if not c["predicted"] and c["actual"]]
    amb=[c for c in cases if any(p in c["text"] for p in JA_AMBIGUOUS)]
    return {"fp":len(fp),"fn":len(fn),
            "dominant":"fn" if len(fn)>len(fp) else "fp" if fp else "none",
            "ambiguous_route_to_llm":len(amb),
            "rule_scope":"deterministic patterns only; ambiguous -> classifier"}

# --- Short-horizon predictions only (resolvable 1-7 days)
def prediction_admissible(horizon_days):
    # True == 1 was admissible and "3" crashed (docs/126).
    return _finite_number(horizon_days) and 0 < horizon_days <= 7

# --- Model abstraction: family is data, no vendor lock-in
class ModelAdapter:
    def __init__(self, family, call):
        self.family=family; self._call=call
    def complete(self, prompt): return self._call(prompt)
def pick_judge(author_family, adapters):
    au = _canon_family(author_family)
    if not au:
        return None  # unnamed author: independence unprovable
    for a in adapters:
        fam = _canon_family(getattr(a, "family", None))
        if fam and fam != au: return a
    return None

# --- Answer gate (Anthropic data-agent pattern, docs/70):
# red flags -> clarify -> existing artifact first -> ranked sources
# -> provenance+owner required -> independent critic. Their numbers
# (95% automated, ~95% accurate with skills, <=21% without, stale
# docs 95->65 in a month, critic +6% at +72% latency) are their
# internal measurements, not ours; here they only set the shape of
# the gate and a claim cap. Our field accuracy stays unmeasured.
SOURCE_RANK = {"semantic_layer":1, "lineage":2, "past_queries":3,
               "docs_decisions":4}
def stale_doc_cap(age_days, base=0.95):
    """Accuracy claim cap as skill/doc ages: 0.95 fresh -> 0.65 at
    30 days (their stale-docs drop) and stays there; past 30 days
    is unmeasured, so no further shape is claimed."""
    # Invalid measurement is unmeasured, never a cap (docs/126):
    # NaN age returned a NaN cap, base=2.0 claimed 200%, and
    # age=-inf claimed fresh. None age: no claim at all.
    if not _finite_number(age_days) or age_days < 0 \
            or not _finite_number(base) or not 0 <= base <= 1:
        return None
    if age_days == 0: return base
    drop = 0.30 * min(age_days, 30) / 30
    return round(base - drop, 4)
def answer_gate(red_flags=(), clarify=None, existing_artifact=None,
                sources=(), provenance=None, skill_age_days=None,
                author_family=None, critic_family=None):
    if isinstance(red_flags, str):
        red_flags = [red_flags]  # bare string is one flag, not chars
    if red_flags:
        return {"route":"stop_owner","reason":list(red_flags)}
    clarify = clarify if isinstance(clarify, dict) else {}
    missing = [k for k in ("period","segment","why")
               if not (isinstance(clarify.get(k), str)
                       and clarify[k].strip())]
    if missing:
        return {"route":"clarify","missing":missing}
    if existing_artifact:
        return {"route":"existing_artifact","artifact":existing_artifact,
                "reason":"dashboard first: do not recompute"}
    if isinstance(sources, str):
        sources = [sources]
    ranked = sorted(sources, key=lambda s: SOURCE_RANK.get(s, 99))
    prov = provenance if isinstance(provenance, dict) else {}
    # Whitespace provenance passed as named source+owner (docs/126).
    if not all(isinstance(prov.get(k), str) and prov[k].strip()
               for k in ("source", "owner")):
        return {"route":"blocked","reason":"provenance source+owner required",
                "ranked_sources":ranked}
    critic, author = _canon_family(critic_family), _canon_family(author_family)
    critic_ok = bool(critic) and bool(author) and critic != author
    return {"route":"answer","ranked_sources":ranked,
            "provenance":prov, "accuracy_cap":stale_doc_cap(skill_age_days),
            "critic_independent":critic_ok,
            "critic_note":"critic only if independent; price latency"}
def skill_sync_check(changed_files, message="", skill_diff=None):
    """Legacy warn-shaped view of skill_sync_gate (docs/77).

    It previously reimplemented a looser rule (.py only, docs/
    counted), so it said ok on 42 of 111 historical commits the
    strict gate blocks. One definition only: warn == blocked.
    skill_doc_files now counts skills/ and SKILL.md only."""
    r = skill_sync_gate(changed_files, message, skill_diff=skill_diff)
    skills = [f for f in changed_files if is_skill_file(f)]
    return {"code_files": r["code_files"],
            "skill_doc_files": len(skills),
            "warn": r["status"] == "blocked",
            "status": r["status"],
            "reason": r.get("reason", "ok")}
def correction_item(report, owner_approved=False):
    """Correction loop: a wrong-answer report becomes a one-line
    fix proposal; it applies only after owner approval."""
    # owner_approved="no" is truthy and read approved (docs/126).
    return {"report":report, "status":"approved" if owner_approved is True else "pending_owner",
            "auto_apply":False}

# --- Skill-sync gate (docs/71): closes 44.7% -> >=90% accounted.
# Strict: docs/ sync does NOT count (docs were 39/39 while skills
# were 17/39). A code change must either touch skills/ (or a
# SKILL.md) or carry an explicit waiver line in the commit message:
#   Skill-sync: none - <reason, at least 10 chars>
# Waived is accounted, not synced; both rates are reported so the
# waiver cannot quietly become the norm (target: waived <=10%).
import re as _re
# Waiver must be its own line: a quoted example of the format inside
# prose must not self-waive, and the reason needs >=10 non-whitespace
# characters (space padding a 1-char reason passed before, docs/73).
_WAIVER = _re.compile(
    r"^\s*skill-sync:\s*none\s*[-—:]\s*(\S.*)$", _re.I | _re.M)
def is_skill_file(f):
    """One skill-file definition for gate, legacy check and CLI
    (docs/78). A SKILL.md counts only as an exact basename:
    endswith("SKILL.md") also matched docs/notSKILL.md, so a
    lookalike filename synced a code commit. skills/ prefix is
    the owner rule as written (any file under skills/)."""
    return f.startswith("skills/") or f == "SKILL.md" \
        or f.endswith("/SKILL.md")
def parse_name_status_z(text):
    """Changed paths from `git diff --name-status -M -z` output
    (docs/79, docs/80). Rename/copy rows carry both paths:
    --name-only shows only the new name, so renaming
    modules/x.py to modules/x.txt staged as no_code. The -z
    form is exact: without it git C-quotes non-ASCII paths
    ("modules/\\346\\227\\245....py"), the trailing quote defeats
    the extension check, and code with a Japanese filename
    staged as no_code (measured in a scratch repo, docs/80)."""
    toks = [t for t in (text or "").split("\0") if t]
    files, i = [], 0
    while i < len(toks):
        status, i = toks[i], i + 1
        n = 2 if status[:1] in ("R", "C") else 1
        files.extend(toks[i:i+n]); i += n
    return files
def skill_diff_sections(full_diff):
    """Skill-file sections of a full `git diff -M` (docs/79).
    The CLI used to diff with only skill paths as pathspec,
    which excludes a rename's source, so git reported the moved
    file as a full addition and a move-only touch counted as
    substantive sync (docs/74 said it must not). Selecting
    sections from the full rename-aware diff keeps the pairing:
    a pure rename section has no +/- lines. Target path comes
    from rename/copy-to when present, else the b/ side."""
    out = []
    for sec in (full_diff or "").split("diff --git ")[1:]:
        target = None
        for ln in sec.splitlines():
            if ln.startswith(("rename to ", "copy to ")):
                target = ln.split(" ", 2)[2]
                break
        if target is None:
            head = sec.splitlines()[0] if sec.splitlines() else ""
            target = head.split(" b/", 1)[-1] if " b/" in head \
                else head
        if is_skill_file(target):
            out.append(sec)
    return "\n".join(out)
def _is_code_file(f):
    """Behavior-changing files, not only .py: the gate's own CI
    workflow and commit-msg hook are enforcement code; weakening
    them without sync/waiver was a silent bypass (docs/73)."""
    # No examples/tests carve-out (docs/81, resolving the
    # docs/80 undecided): example labs are shipped runnable
    # code (139 code files, 7 labs, 5 run in CI) and tests are
    # the proof surface; weakening either without sync/waiver
    # was a silent bypass. The carve-out was a constructed
    # premise, not the owner rule. Extension/path rules below
    # still apply everywhere, so example READMEs and nested
    # .github workflows stay no_code (fixture HTML is code
    # since docs/86).
    lf = f.lower()
    if lf.endswith((".py", ".pyw", ".js", ".sh")):
        return True
    if f.startswith(".githooks/"):
        return True
    if f.startswith(".github/workflows/") \
            and lf.endswith((".yml", ".yaml")):
        return True
    # Deploy/build files decide what runs, when, and with what
    # dependencies (docs/75): a timer, compose file, Dockerfile or
    # pyproject change is behavior change, not documentation.
    # Path/name-scoped, not extension-wide: eval/result JSON and
    # templates stay data, and deploy README stays docs.
    base = lf.rsplit("/", 1)[-1]
    if base in ("dockerfile", "makefile", "pyproject.toml",
                "crontab", "crontab.example",
                "docker-compose.yml", "docker-compose.yaml",
                "compose.yml", "compose.yaml") \
            or base.startswith("dockerfile."):
        return True
    # Dependency pins are the same class (docs/84): pyproject
    # counted since docs/75 but requirements.txt did not, so a
    # pin-only change in any of the 4 measured lab files staged
    # as no_code. Basename-scoped, not .txt-wide: 39 .txt files
    # are mostly corpus/results, and gating those manufactures
    # waiver creep. Exact basename only: a requirements-*.txt
    # variant pattern also matches prose (requirements-notes.txt)
    # and no variant file exists in this repo; variant naming
    # stays undecided until measured.
    if base == "requirements.txt":
        return True
    # The demo answer key is proof input (docs/85, resolving
    # the docs/76 demo-JSON premise): starter/chief/cli.py
    # scores demo extraction against starter/demo/expected.json
    # titles, so softening the key raises demo metrics silently,
    # the docs/82/83 gold hole in the starter itself. Exact path
    # only: demo/chat.json is the input fixture (model/demo
    # inputs stay no_code, docs/83) and a basename pattern would
    # also match prose or results named expected.json elsewhere.
    if f == "starter/demo/expected.json":
        return True
    # HTML is shipped surface, not prose (docs/86): .js was code
    # since docs/73 but the pages loading it were not. Measured
    # 18 HTML files: 1 web UI loading 5 gated .js files, 10 demo
    # site pages served and navigated by the browser lab, 6
    # test-fixture pages defining pass/fail expectations, and 1
    # results output. Weakening a fixture or the demo site
    # changes what tests prove, the docs/81/83 hole in HTML.
    # Results outputs stay no_code (routine regeneration must
    # not manufacture waiver creep); .htm has no measured file
    # and stays undecided.
    if lf.endswith(".html") and "/results/" not in lf \
            and not lf.startswith("results/"):
        return True
    if lf.endswith((".service", ".timer", ".plist")):
        return True
    if f.startswith("starter/deploy/") and not lf.endswith(".md"):
        return True
    # Runtime config is behavior, not data (docs/76, resolving the
    # docs/75 undecided): starter/config/schedule.json cadence and
    # action fields are consumed by run-due/scheduler, and
    # dependabot config drives automation. Path-scoped only:
    # eval/demo/result JSON and templates stay data.
    if f.startswith("starter/config/") and not lf.endswith(".md"):
        return True
    # Eval inputs define proof (docs/82, resolving the docs/81
    # undecided): starter/eval set/holdout/manifest files are
    # consumed by eval code, and deleting hard heldout cases
    # raises scores silently, the same hole as weakening a test.
    # *-results.json are outputs, not inputs: gating routine
    # regeneration would manufacture waiver creep (2 results-only
    # commits in history); result tampering stays undecided.
    if f.startswith("starter/eval/") \
            and lf.endswith((".json", ".jsonl")) \
            and not lf.endswith("-results.json"):
        return True
    # Example-lab proof inputs are the same hole (docs/83,
    # resolving the docs/82 undecided): gold/question files in
    # 3 labs define the expected answers their evaluators score
    # against, so softening them raises lab scores silently.
    # Measured scope: 5 of 13 example data/eval/gold JSON/CSV
    # files; the other 8 (coefficients, anchors, headlines,
    # prices, public reference) are model/demo inputs, and the
    # 156 results JSON are outputs, so both stay no_code and
    # routine data edits do not manufacture waiver creep.
    if f.startswith("examples/") \
            and lf.endswith((".json", ".jsonl")) \
            and ("/eval/" in lf or "/gold/" in lf
                 or base.startswith("gold")):
        return True
    # Fixture data is proof input (docs/90): fixture HTML has
    # been code since docs/86 and fixture JS since docs/73, but
    # the 7 XML feed fixtures and 1 JSON fixture the snapshot
    # tests copy and assert against staged as no_code, so
    # emptying a feed changed what the tests prove silently.
    # Segment-scoped to fixtures/ and measured extensions only:
    # XML/JSON elsewhere (208 JSON, mostly results) stays data,
    # and unmeasured fixture extensions (csv/txt) stay
    # undecided rather than gated by analogy.
    if lf.endswith((".xml", ".json")) \
            and ("/fixtures/" in lf
                 or lf.startswith("fixtures/")):
        return True
    return f in (".github/dependabot.yml", ".github/dependabot.yaml")
def _skill_diff_substantive(diff):
    """Sync means net-new skill content, not a touch (docs/74).
    Whitespace-only, reindent, blank-line, move-only and
    deletion-only skill diffs add no stripped line beyond what was
    removed, so they do not count. A line-count threshold was
    rejected: real synced commits add a whole paragraph in 2 diff
    lines. Deletion-only correction is legitimate but must use the
    waiver, so the exception stays visible."""
    from collections import Counter
    added, removed = Counter(), Counter()
    for line in (diff or "").splitlines():
        if line.startswith(("+++", "---")):
            continue
        if line.startswith("+"):
            added[line[1:].strip()] += 1
        elif line.startswith("-"):
            removed[line[1:].strip()] += 1
    return any(text and added[text] > removed[text] for text in added)
def skill_sync_gate(changed_files, message="", skill_diff=None):
    code = [f for f in changed_files if _is_code_file(f)]
    skills = [f for f in changed_files if is_skill_file(f)]
    if not code:
        return {"pass":True,"status":"no_code","code_files":0}
    # skill_diff=None keeps the filename-only verdict for callers
    # without diff access; the CLI always passes the real diff.
    if skills and (skill_diff is None
                   or _skill_diff_substantive(skill_diff)):
        return {"pass":True,"status":"synced","code_files":len(code),
                "skill_files":len(skills)}
    m = _WAIVER.search(message or "")
    if m and len(_re.sub(r"\s", "", m.group(1))) >= 10:
        return {"pass":True,"status":"waived","code_files":len(code),
                "reason":m.group(1).strip()}
    return {"pass":False,"status":"blocked","code_files":len(code),
            "reason":"code changed, no skill sync and no "
                     "'Skill-sync: none - <reason>' waiver"}
def skill_sync_rate(records):
    """records: gate results. no_code records are excluded, never
    silently counted as blocked. Returns synced, waived, blocked
    counts and synced/accounted rates (None when no code commits:
    unmeasured, not zero)."""
    recs = [r for r in records
            if r.get("status") in ("synced", "waived", "blocked")]
    n = len(recs)
    s = sum(r["status"]=="synced" for r in recs)
    w = sum(r["status"]=="waived" for r in recs)
    return {"code_commits":n,"synced":s,"waived":w,
            "blocked":n-s-w,
            "sync_rate":round(s/n,4) if n else None,
            "accounted_rate":round((s+w)/n,4) if n else None,
            "waived_rate":round(w/n,4) if n else None}
