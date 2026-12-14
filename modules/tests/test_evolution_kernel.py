import sys, os, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
from evolution_kernel import *

def test_envelope_ignores_llm_claim():
    r=route_action("send_message", llm_claims_reversible=True)
    assert r["route"]=="owner_queue" and r["llm_claim_ignored"]
    assert route_action("draft")["route"]=="execute"
    assert route_action("unknown_tool")["route"]=="owner_queue"

def test_adoption_rules():
    assert adopt(0.5,0.6,"qwen","Muse")["decision"]=="adopt"
    assert adopt(0.5,0.6,"Muse","Muse")["decision"]=="reject"
    assert adopt(0.5,0.6,"qwen","Muse",unknown_tasks=False)["decision"]=="reject"
    assert adopt(0.6,0.5,"qwen","Muse")["decision"]=="rollback"
    assert adopt(0.5,0.5,"qwen","Muse",complexity_delta=-3)["decision"]=="adopt"
    assert adopt(0.5,0.5,"qwen","Muse",complexity_delta=3)["decision"]=="reject"

def test_adoption_invalid_shapes_never_adopt():
    nan, inf = float("nan"), float("inf")
    bad = [
        adopt(0.5,nan,"qwen","Muse"), adopt(nan,0.5,"qwen","Muse"),
        adopt(0.5,inf,"qwen","Muse"), adopt(False,True,"qwen","Muse"),
        adopt("1","2","qwen","Muse"),
        adopt(0.5,0.6,"Muse ","Muse"), adopt(0.5,0.6,"qwen",""),
        adopt(0.5,0.6,"qwen",None),
        adopt(0.5,0.6,"qwen","Muse",unknown_tasks="no"),
        adopt(0.5,0.5,"qwen","Muse",cost_delta=-inf),
        adopt(0.5,0.5,"qwen","Muse",complexity_delta=nan),
    ]
    assert all(r["decision"]=="reject" for r in bad)
    # normal paths unchanged
    assert adopt(0.5,0.6,"qwen","Muse")["decision"]=="adopt"
    assert adopt(0.5,0.5,"qwen","Muse",cost_delta=-1.0)["decision"]=="adopt"

def test_rollback_restores():
    s=snapshot({"a":1}); out=rollback(s,{"a":2})
    assert out["restored"]=={"a":1}

def test_benchmark_compare():
    c=benchmark_compare({"acc":0.5,"time_s":2},{"acc":0.6,"time_s":1})
    assert c["acc"]["improved"] and c["time_s"]["improved"]

def test_memory_hygiene():
    now=time.time()
    recs=[{"text":"X","ts":now,"key":"k"},{"text":"x ","ts":now,"key":"k"},
          {"text":"Y","ts":now-200*86400,"key":"k"}]
    h=memory_hygiene(recs,now=now)
    assert h["duplicates_removed"]==1 and h["stale_decayed"]==1
    assert len(h["contradictions"])==1

def test_ja_and_prediction_and_judge():
    cases=[{"text":"検討します","predicted":True,"actual":False},
           {"text":"対応お願いします","predicted":False,"actual":True},
           {"text":"至急","predicted":False,"actual":True}]
    e=classify_ja_errors(cases)
    assert e["fn"]==2 and e["dominant"]=="fn" and e["ambiguous_route_to_llm"]==1
    assert prediction_admissible(7) and not prediction_admissible(30)
    a=ModelAdapter("Muse",lambda p:p); b=ModelAdapter("qwen",lambda p:p)
    assert pick_judge("Muse",[a,b]).family=="qwen"
    assert pick_judge("Muse",[a]) is None

class T(unittest.TestCase):
    test_envelope_ignores_llm_claim=staticmethod(test_envelope_ignores_llm_claim)
    test_adoption_rules=staticmethod(test_adoption_rules)
    test_rollback_restores=staticmethod(test_rollback_restores)
    test_benchmark_compare=staticmethod(test_benchmark_compare)
    test_memory_hygiene=staticmethod(test_memory_hygiene)
    test_ja_and_prediction_and_judge=staticmethod(test_ja_and_prediction_and_judge)

if __name__=='__main__': unittest.main()

def test_answer_gate_order():
    assert answer_gate(red_flags=["pii"])["route"]=="stop_owner"
    r=answer_gate(clarify={"period":"2026-11"})
    assert r["route"]=="clarify" and r["missing"]==["segment","why"]
    ok={"period":"2026-11","segment":"all","why":"review"}
    assert answer_gate(clarify=ok,existing_artifact="dash/1")["route"]=="existing_artifact"
    assert answer_gate(clarify=ok)["route"]=="blocked"
    r=answer_gate(clarify=ok,sources=["docs_decisions","semantic_layer"],
                  provenance={"source":"semantic_layer","owner":"team-a"},
                  skill_age_days=30,author_family="Muse",critic_family="qwen")
    assert r["route"]=="answer" and r["ranked_sources"][0]=="semantic_layer"
    assert r["accuracy_cap"]==0.65 and r["critic_independent"]
    r2=answer_gate(clarify=ok,provenance={"source":"s","owner":"o"},
                   author_family="Muse",critic_family="Muse")
    assert not r2["critic_independent"] and r2["accuracy_cap"] is None

def test_stale_cap_and_sync_and_correction():
    assert stale_doc_cap(0)==0.95 and stale_doc_cap(15)==0.80
    assert stale_doc_cap(90)==0.65 and stale_doc_cap(None) is None
    assert skill_sync_check(["modules/x.py"])["warn"]
    assert not skill_sync_check(["modules/x.py","skills/y/SKILL.md"])["warn"]
    assert not skill_sync_check(["docs/70.md"])["warn"]
    c=correction_item("wrong number")
    assert c["status"]=="pending_owner" and not c["auto_apply"]

class T2(unittest.TestCase):
    test_answer_gate_order=staticmethod(test_answer_gate_order)
    test_stale_cap_and_sync_and_correction=staticmethod(test_stale_cap_and_sync_and_correction)

def test_skill_sync_gate_strict():
    # docs/ sync no longer counts: that was the 44.7% hole
    assert skill_sync_gate(["modules/x.py","docs/71.md"])["status"]=="blocked"
    assert not skill_sync_gate(["modules/x.py"])["pass"]
    assert skill_sync_gate(["modules/x.py","skills/y/SKILL.md"])["status"]=="synced"
    w=skill_sync_gate(["modules/x.py"],"fix\n\nSkill-sync: none - internal rename, no behavior change")
    assert w["pass"] and w["status"]=="waived"
    assert not skill_sync_gate(["modules/x.py"],"Skill-sync: none - x")["pass"]
    assert skill_sync_gate(["docs/71.md"])["status"]=="no_code"
    r=skill_sync_rate([{"status":"synced"}]*17+[{"status":"blocked"}]*22)
    assert r["sync_rate"]==round(17/39,4) and r["accounted_rate"]==r["sync_rate"]

class T3(unittest.TestCase):
    test_skill_sync_gate_strict=staticmethod(test_skill_sync_gate_strict)

def test_skill_sync_gate_bypasses_closed():
    # docs/73: enforcement files are code; waiver cannot be quoted
    # prose or space-padded; no_code never counts as blocked.
    for f in [".github/workflows/test.yml", ".githooks/commit-msg",
              "starter/install.sh", "modules/X.PY", "modules/x.pyw"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    assert skill_sync_gate(["examples/x/.github/workflows/t.yml"])["status"] == "no_code"
    assert not skill_sync_gate(
        ["modules/x.py"], "fix\n\nSkill-sync: none - a         ")["pass"]
    assert not skill_sync_gate(
        ["modules/x.py"],
        'add "Skill-sync: none - your reason here" to waive')["pass"]
    assert skill_sync_gate(
        ["modules/x.py"],
        "fix\n\nSkill-sync: none - internal rename only")["status"] == "waived"
    r = skill_sync_rate([{"status": "synced"}, {"status": "no_code"},
                         {"status": "waived"}])
    assert r["code_commits"] == 2 and r["blocked"] == 0
    assert r["waived_rate"] == 0.5 and r["accounted_rate"] == 1.0
    assert skill_sync_rate([{"status": "no_code"}])["sync_rate"] is None

class T4(unittest.TestCase):
    test_skill_sync_gate_bypasses_closed = staticmethod(
        test_skill_sync_gate_bypasses_closed)

def test_skill_sync_requires_net_new_content():
    # docs/74: a whitespace/move/deletion-only skill touch is not sync;
    # a 2-line paragraph addition is (line thresholds false-block it).
    files = ["modules/x.py", "skills/y/SKILL.md"]
    for diff in ["-foo\n+foo   \n", "+\n+\n", "-  foo bar\n+foo bar\n",
                 "-para one\n+para one\n", "-wrong guidance line\n"]:
        assert skill_sync_gate(files, "fix", skill_diff=diff)["status"] \
            == "blocked", diff
    for diff in ["+\n+New rule: net-new content counts.\n",
                 "-old rule text\n+new rule text\n"]:
        assert skill_sync_gate(files, "fix", skill_diff=diff)["status"] \
            == "synced", diff
    # waiver still accounts a deletion-only correction, visibly
    w = skill_sync_gate(files,
        "fix\n\nSkill-sync: none - deletion-only skill correction",
        skill_diff="-wrong guidance line\n")
    assert w["status"] == "waived"

class T5(unittest.TestCase):
    test_skill_sync_requires_net_new_content = staticmethod(
        test_skill_sync_requires_net_new_content)

def test_skill_sync_deploy_files_are_code():
    # docs/75: deploy/build files decide what runs and when; a
    # timer/compose/Dockerfile/pyproject-only commit is code, while
    # deploy README and result JSON stay docs/data.
    for f in ["starter/deploy/chief.timer",
              "starter/deploy/docker-compose.yml",
              "starter/deploy/Dockerfile",
              "starter/deploy/crontab.example",
              "starter/deploy/com.example.chief.plist",
              "starter/pyproject.toml", "Makefile"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["starter/deploy/README.md",
              "starter/eval/pilot-results.json"]:
        assert skill_sync_gate([f])["status"] == "no_code", f
    # docs/81: example deploy files are code too (no carve-out)
    for f in ["examples/x/pyproject.toml",
              "examples/x/deploy/Dockerfile"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    assert skill_sync_gate(
        ["starter/deploy/chief.timer", "skills/y/SKILL.md"]
    )["status"] == "synced"

class T6(unittest.TestCase):
    test_skill_sync_deploy_files_are_code = staticmethod(
        test_skill_sync_deploy_files_are_code)

def test_skill_sync_runtime_config_is_code():
    # docs/76: runtime config decides cadence/action; eval/demo
    # JSON and templates stay data. Resolves docs/75 undecided.
    for f in ["starter/config/schedule.json",
              ".github/dependabot.yml", ".github/dependabot.yaml"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["starter/eval/pilot-results.json",
              "starter/demo/chat.json",
              "templates/role-manifest.yaml",
              "starter/config/README.md",
              "examples/x/starter/config/schedule.json"]:
        assert skill_sync_gate([f])["status"] == "no_code", f
    assert skill_sync_gate(
        ["starter/config/schedule.json", "skills/y/SKILL.md"]
    )["status"] == "synced"

class T7(unittest.TestCase):
    test_skill_sync_runtime_config_is_code = staticmethod(
        test_skill_sync_runtime_config_is_code)

def test_skill_sync_check_matches_gate():
    # docs/77: legacy check must not contradict the strict gate.
    for files in [["modules/x.py", "docs/71.md"],
                  ["starter/config/schedule.json"],
                  [".github/workflows/ci.yml"], ["scripts/x.sh"]]:
        assert skill_sync_check(files)["warn"], files
        assert skill_sync_check(files)["status"] == "blocked"
    assert not skill_sync_check(
        ["modules/x.py", "skills/y/SKILL.md"])["warn"]
    assert not skill_sync_check(["docs/70.md"])["warn"]
    assert skill_sync_check(["modules/x.py", "docs/71.md"]
                            )["skill_doc_files"] == 0
    w = skill_sync_check(
        ["modules/x.py"],
        "fix\n\nSkill-sync: none - internal rename only")
    assert not w["warn"] and w["status"] == "waived"

class T8(unittest.TestCase):
    test_skill_sync_check_matches_gate = staticmethod(
        test_skill_sync_check_matches_gate)

def test_skill_file_basename_exact():
    # docs/78: endswith("SKILL.md") synced lookalike filenames.
    for f in ["docs/notSKILL.md", "docs/xSKILL.md", "a/bSKILL.md"]:
        assert not is_skill_file(f), f
        assert skill_sync_gate(["modules/x.py", f],
                               skill_diff="+new line\n"
                               )["status"] == "blocked", f
        assert skill_sync_check(["modules/x.py", f]
                                )["skill_doc_files"] == 0, f
    for f in ["SKILL.md", "anywhere/SKILL.md", "skills/y.md",
              "skills/y/skill.yaml"]:
        assert is_skill_file(f), f
        assert skill_sync_gate(["modules/x.py", f],
                               skill_diff="+new line\n"
                               )["status"] == "synced", f

class T9(unittest.TestCase):
    test_skill_file_basename_exact = staticmethod(
        test_skill_file_basename_exact)

def test_skill_sync_rename_aware_enumeration():
    # docs/79: --name-only hid a rename's source, so renaming code
    # to .txt staged as no_code; a skill-only pathspec diff broke
    # rename pairing, so a move into skills/ looked like a full
    # addition and synced. Both paths + full-diff sections now.
    files = parse_name_status_z(
        "R100\0modules/x.py\0modules/x.txt\0M\0docs/79.md\0")
    assert files == ["modules/x.py", "modules/x.txt", "docs/79.md"]
    assert skill_sync_gate(files)["status"] == "blocked"
    move = ("diff --git a/docs/notes.md b/skills/notes.md\n"
            "similarity index 100%\n"
            "rename from docs/notes.md\n"
            "rename to skills/notes.md\n"
            "diff --git a/modules/x.py b/modules/x.py\n"
            "--- a/modules/x.py\n+++ b/modules/x.py\n"
            "@@ -1 +1,2 @@\n y=2\n+z=3\n")
    r = skill_sync_gate(
        ["docs/notes.md", "skills/notes.md", "modules/x.py"],
        skill_diff=skill_diff_sections(move))
    assert r["status"] == "blocked", r
    edit = ("diff --git a/skills/a.md b/skills/a.md\n"
            "--- a/skills/a.md\n+++ b/skills/a.md\n"
            "@@ -1 +1,2 @@\n old\n+new guidance line\n")
    assert skill_sync_gate(
        ["modules/x.py", "skills/a.md"],
        skill_diff=skill_diff_sections(edit))["status"] == "synced"
    # Code-only diff sections never leak into the skill diff.
    assert skill_diff_sections(move).count("+z=3") == 0

class T10(unittest.TestCase):
    test_skill_sync_rename_aware_enumeration = staticmethod(
        test_skill_sync_rename_aware_enumeration)


def test_skill_sync_exact_paths():
    # docs/80: without -z, git C-quotes non-ASCII paths and the
    # trailing quote defeats the extension check, so code with a
    # Japanese filename staged as no_code. -z paths are exact,
    # including quotes and spaces in names.
    files = parse_name_status_z(
        "A\0modules/\u65e5\u672c\u8a9e.py\0"
        "A\0modules/quo\"te.py\0M\0docs/80.md\0")
    assert files[0].endswith(".py") and files[1].endswith(".py")
    assert skill_sync_gate(files)["status"] == "blocked"
    # quotepath=false diff header: Japanese skill path matches.
    edit = ("diff --git a/skills/\u65e5\u672c.md "
            "b/skills/\u65e5\u672c.md\n"
            "--- a/skills/\u65e5\u672c.md\n"
            "+++ b/skills/\u65e5\u672c.md\n"
            "@@ -1 +1,2 @@\n old\n+new guidance line\n")
    assert skill_sync_gate(
        ["modules/x.py", "skills/\u65e5\u672c.md"],
        skill_diff=skill_diff_sections(edit))["status"] == "synced"

class T11(unittest.TestCase):
    test_skill_sync_exact_paths = staticmethod(
        test_skill_sync_exact_paths)


def test_skill_sync_no_examples_tests_carveout():
    # docs/81: examples/tests blanket exclusion removed. Example
    # lab code and test code are code; a test-only weakening must
    # sync or waive visibly. Non-code under those trees (README,
    # nested workflows GitHub never runs) stays no_code. Fixture
    # HTML left this list in docs/86: it defines pass/fail.
    for f in ["examples/lab/agent.py", "examples/lab/web/app.js",
              "examples/lab/run.sh", "modules/tests/test_x.py",
              "starter/tests/test_x.py", "tests/test_x.py"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["examples/lab/README.md",
              "examples/x/.github/workflows/t.yml",
              "examples/x/starter/config/schedule.json"]:
        assert skill_sync_gate([f])["status"] == "no_code", f
    w = skill_sync_gate(["modules/tests/test_x.py"],
        "fix\n\nSkill-sync: none - test-only flaky fix, no behavior")
    assert w["status"] == "waived"

class T12(unittest.TestCase):
    test_skill_sync_no_examples_tests_carveout = staticmethod(
        test_skill_sync_no_examples_tests_carveout)


def test_skill_sync_eval_inputs_are_code():
    # docs/82: eval set/holdout/manifest files define proof;
    # editing them must sync or waive. Results are outputs and
    # stay no_code. Example-lab gold/question inputs became
    # code in docs/83; see the next test.
    for f in ["starter/eval/external-heldout-set.json",
              "starter/eval/blind_safety_holdout.jsonl",
              "starter/eval/blind_safety_manifest.json"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["starter/eval/language-results.json",
              "starter/eval/README.md",
              "examples/rag-eval-lab/results/eval_results.json"]:
        assert skill_sync_gate([f])["status"] == "no_code", f

def test_skill_sync_example_gold_inputs_are_code():
    # docs/83: example-lab gold/question files define expected
    # answers; softening them must sync or waive. Model/demo
    # inputs and results outputs stay no_code.
    for f in ["examples/rag-eval-lab/eval/questions.json",
              "examples/rag-eval-lab/data/gold_chunks.json",
              "examples/rag-eval-lab/data/gold_paragraphs.json",
              "examples/user-spend-model-lab/data/gold.json",
              "examples/multi-agent-langgraph-lab/gold/required_items.json"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["examples/user-spend-model-lab/data/coefficients.json",
              "examples/trading-research-agents-lab/data/headlines.json",
              "examples/rag-eval-lab/results/eval_results.json",
              "examples/rag-eval-lab/data/LABELING.md"]:
        assert skill_sync_gate([f])["status"] == "no_code", f

def test_skill_sync_requirements_are_code():
    # docs/84: dependency pins decide what runs, same class as
    # pyproject.toml (docs/75); a pin-only change must sync or
    # waive. Corpus/results .txt stays no_code.
    for f in ["examples/browser-agent-lab/requirements.txt",
              "examples/autonomous-baseline-agent/requirements.txt",
              "starter/requirements.txt"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["examples/multi-agent-langgraph-lab/corpus/agents.txt",
              "examples/agent-ready-jp-lab/results/optimization-pack/llms.txt",
              "docs/requirements-notes.txt"]:
        assert skill_sync_gate([f])["status"] == "no_code", f

def test_skill_sync_demo_expected_is_code():
    # docs/85: the demo answer key defines the titles demo
    # extraction is scored against; softening it must sync or
    # waive. The input fixture and lookalike paths stay no_code.
    assert skill_sync_gate(
        ["starter/demo/expected.json"])["status"] == "blocked"
    for f in ["starter/demo/chat.json",
              "examples/x/starter/demo/expected.json",
              "docs/expected.json",
              "starter/training/config.json"]:
        assert skill_sync_gate([f])["status"] == "no_code", f
    assert skill_sync_gate(
        ["starter/demo/expected.json", "skills/y/SKILL.md"]
    )["status"] == "synced"

def test_skill_sync_html_is_code():
    # docs/86: HTML pages are shipped surface / proof fixtures,
    # not prose; results outputs stay no_code.
    for f in ["examples/agent-ready-jp-lab/web/index.html",
              "examples/browser-agent-lab/site/login.html",
              "examples/agent-ready-jp-lab/tests/fixtures/good.html",
              "examples/browser-agent-lab/tests/fixtures/site/order.html"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["examples/agent-ready-jp-lab/results/optimization-pack/page-optimized.html",
              "results/report.html",
              "docs/page.htm"]:
        assert skill_sync_gate([f])["status"] == "no_code", f
    assert skill_sync_gate(
        ["examples/browser-agent-lab/site/index.html",
         "skills/y/SKILL.md"])["status"] == "synced"

def test_skill_sync_fixture_data_is_code():
    # docs/90: XML/JSON under a fixtures/ segment are proof
    # inputs the snapshot tests assert against; the same
    # extensions elsewhere stay data.
    for f in ["examples/autonomous-baseline-agent/fixtures/arxiv_cs_ai.xml",
              "examples/autonomous-baseline-agent/fixtures/hackernews.json",
              "fixtures/feed.xml"]:
        assert skill_sync_gate([f])["status"] == "blocked", f
    for f in ["examples/rag-eval-lab/results/run.json",
              "docs/architecture.xml",
              "examples/x/fixtures/prices.csv",
              "examples/x/fixtures/notes.txt"]:
        assert skill_sync_gate([f])["status"] == "no_code", f
    assert skill_sync_gate(
        ["examples/autonomous-baseline-agent/fixtures/arxiv_cs_ai.xml",
         "skills/y/SKILL.md"])["status"] == "synced"

class T13(unittest.TestCase):
    test_skill_sync_eval_inputs_are_code = staticmethod(
        test_skill_sync_eval_inputs_are_code)
    test_skill_sync_example_gold_inputs_are_code = staticmethod(
        test_skill_sync_example_gold_inputs_are_code)
    test_skill_sync_requirements_are_code = staticmethod(
        test_skill_sync_requirements_are_code)
    test_skill_sync_demo_expected_is_code = staticmethod(
        test_skill_sync_demo_expected_is_code)
    test_skill_sync_html_is_code = staticmethod(
        test_skill_sync_html_is_code)
    test_skill_sync_fixture_data_is_code = staticmethod(
        test_skill_sync_fixture_data_is_code)

def test_kernel_nonadopt_surfaces_never_mint():
    # docs/126: adopt() was hardened (docs/112) but the other
    # kernel surfaces still minted independence/improvement/
    # approval, and rollback restored forged state.
    nan, inf = float("nan"), float("inf")
    a = ModelAdapter(" Claude ", lambda p: p)
    assert pick_judge("claude", [a]) is None
    assert pick_judge("", [ModelAdapter("qwen", lambda p: p)]) is None
    assert adopt(0.5, 0.6, "ｃｌａｕｄｅ", "claude")["decision"] == "reject"
    ok = {"period": "p", "segment": "s", "why": "w"}
    r = answer_gate(clarify=ok, provenance={"source": " ", "owner": "o"},
                    author_family="claude", critic_family=" Claude ")
    assert r["route"] == "blocked"
    r = answer_gate(clarify=ok, provenance={"source": "s", "owner": "o"},
                    author_family="claude", critic_family=" Claude ",
                    skill_age_days=nan)
    assert not r["critic_independent"] and r["accuracy_cap"] is None
    assert stale_doc_cap(0, base=2.0) is None
    assert stale_doc_cap(-inf) is None and stale_doc_cap(True) is None
    c = benchmark_compare({"acc": 0.5, "loss_cost": 10}, {"acc": inf})
    assert not c["acc"]["improved"] and c["acc"]["status"] == "unmeasured"
    assert c["loss_cost"]["status"] == "unmeasured"  # vanished, not dropped
    assert benchmark_compare({"acc": 0.5}, {"acc": 0.6})["acc"]["improved"]
    assert not prediction_admissible(True)
    assert not prediction_admissible("3") and prediction_admissible(7)
    assert correction_item("x", owner_approved="no")["status"] == "pending_owner"
    assert correction_item("x", owner_approved=True)["status"] == "approved"
    state = {"a": [1]}; snap = snapshot(state); state["a"].append(2)
    assert rollback(snap, {"a": 9})["restored"] == {"a": [1]}
    for bad in ({"state": {"evil": 1}, "hash": "deadbeef"},
                dict(snap, state={"a": [999]})):
        try:
            rollback(bad, {"a": 2}); assert False, bad
        except ValueError:
            pass
    h = memory_hygiene([{"text": "x", "ts": 2000, "weight": 1.0}], now=1000)
    assert h["kept"][0]["weight"] == 1.0  # future ts: no amplification
    for fn in (lambda: memory_hygiene([{"text": "y", "weight": nan}], now=1),
               lambda: memory_hygiene([], now=1, stale_days=0),
               lambda: classify_ja_errors(
                   [{"text": "t", "predicted": "no", "actual": False}])):
        try:
            fn(); assert False
        except ValueError:
            pass

class T14(unittest.TestCase):
    test_kernel_nonadopt_surfaces_never_mint = staticmethod(
        test_kernel_nonadopt_surfaces_never_mint)
