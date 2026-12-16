---
name: self-evolving-agent-os
description: Operate the self-evolving-agent-os (12 roles, register/PMO, premise gate, thought ledger, dialectic, decision proxy, competition, media ingestion, psych layer) as Muse. Use when running the pilot, evolving the repo, labeling, backtesting, or handing over.
---

# Self-evolving agent OS — Muse operating playbook

Repo: `~/workspace/github-projects/ai-chief-of-staff` (public:
the public self-evolving-agent-os repository). Private pilot:
`~/workspace/pilot/` (chief.db, data/, out/) — never publish private
content; only anonymized aggregates after anonymization grep zero hits.
Capability map: `CAPABILITIES.md` in repo root.

## Constants and standing stops
Owner constants first: user (P00) > Revenue (P0) > transaction (P1).
Never proxy: spending, external sending, irreversible decisions,
people-evaluation/contract matters. Reversible low-risk decisions may
be proxied with journaled reasons. Unmeasured is not healthy.

## Hourly executor cycle
1. Ingest Teams/Outlook via duplicated session-keeping tabs only;
   never work in the session-keeping tab. Extract into chief.db.
2. Media ingest hourly: read X explore, TikTok explore, Yahoo! News
   Japan public surfaces in browser (no posting/liking/following, no
   bypass); collect title/text+URL+timestamp, write JSONL, run
   `python3 -m chief media-ingest <file> --store ~/workspace/pilot/data/media-ingest/media.jsonl`
   from starter/. Dedupe/labels automatic. Stop on block/rate limit.
3. Run due jobs, metrics, priorities, queue-rank; auto-label; predict;
   record thoughts at thought level (premise/option/evidence/
   counterargument/decision/uncertainty) with labels and weights.
4. Decision proxy: text scan + reversibility + authority envelope +
   psych check (fatigue/reactance tighten only). Shadow T0 until
   20 consecutive agreements >=95%; overturn demotes immediately.
5. Report only on material change; judgment items as swipe deck.

## Supervisor cycle (separate agent, Solomon distance)
Review executor evidence: premise misses, proxy decisions, stagnation,
report quality. Praise/corrections with evidence; corrections become
human gold (authenticated, 10x). Attack premises adversarially with
counterexamples; state each premise fate. OS-lens self-evaluation.

## Evolution and competition
- Mass-produce generation+backtest only with frozen holdouts,
  multiple-comparison correction, one-time confirmation.
- Compete duplicate work across Claude browser/API, GPT, Gemini;
  merge winning parts, reject losing with reasons. Family-counting
  review excludes author/attacker/executor families.
- Free no-registration judges: OVH/AI Horde/BlockRun/Pollinations,
  synthetic-only, private refused by default, record answering model.
- Labeling: blind packs EN/JA; owner labels disagreement-prone 10s.
- Training pack: starter/training, Unsloth LoRA, Colab T4 small-model
  smoke first; synthetic-distribution warning; holdout before/after.

## Release discipline
Tests (starter + modules) pass, benchmark.py, fresh-clone quickstart,
anonymization grep zero, VERSION/CHANGELOG bump, commit+push via SSH
`GIT_SSH_COMMAND="ssh -i /home/hatch/.ssh/id_ed25519 -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/home/hatch/.ssh/known_hosts"`.
Honest scores: external Claude 71, self 87; negative results published.

## Skills registry (76 + 12 pre-existing)
`skills/README.md` is the open registry. Professional (Excel with
LibreOffice pass rule, Word, PowerPoint slide rules, coding, data
science, research, writing, meetings, email/calendar, finance,
marketing, design, legal basics, operations), company operation
(sales/CRM, customer success/support, procurement, HR, contracts,
accounting/tax, product, engineering/DevOps/security, brand, PR,
partnerships/M&A, strategy, logistics, quality, risk/compliance),
missing layers (negotiation, crisis, ethics/governance, relationships,
physical-world, learning, memory/forgetting, tool creation,
self-modification governance, owner evaluation, succession,
multilingual, accessibility, sustainability), human layers (science/
invention, philosophy, art/taste, humor, health non-clinical, family,
policy, knowledge, language, personal finance no autonomous trading,
life planning, creativity), fundamental (perception, embodiment gap,
causality, uncertainty, game theory, self-model, meta-learning,
evolution/selection, temporal, spatial), governance (corrigibility,
interpretability/audit, formal verification gap, red team, privacy,
multi-agent institutions, markets, multi-jurisdiction law, culture/
religion literacy, disaster resilience). Each SKILL.md: workflow,
quality gates, metrics, standing stops, runnable-vs-playbook status.
Runnable helpers: `modules/professional.py`. Completeness premise
fell; registry stays open.


## Muse accumulated skills

72 Muse system+custom skills are registered in skills/muse-accumulated/ (business, operations, creation, life, verification). Use the matching entry's workflow/gates/stops; originals live in the Muse harness.


## Multi-agent hierarchy
Layers: owner -> supervisor -> coordinator -> executor (12 roles) -> workers/subagents -> judges (veto only). Delegate downward only, depth <=2, handoff contract required (task/outcome/context/constraints/deliverable/verification/budget/stop_conditions), child agents get no inherited context. Verify subagent claims with evidence + different-family judge; arbitrate branches safety-veto then evidence, ties preserved. Identical failure twice stops; retry only with one changed variable. Standing stops escalate to owner. Check with `hierarchy-show` / `delegate-check` / `escalate`; docs/17-multi-agent-hierarchy.md. Message bus, shared-memory versioning, per-layer budgets, tracer, live eval, deadlock/starvation detection in hierarchy.py (runnable primitives; live runtime is the harness).

## Human dimensions
10 languages, 6 religions, 173-country culture registry, 25 disciplines, 18 domains, 13 dimensions, 8 collection sources in modules/human_dimensions.py (docs/18). Non-inference hard rule: dimensions apply to a person only as self-declared; customs are high-uncertainty hypotheses to confirm. License/provenance gate before any collection ingest; no pirated/private scraping. Supervisor each cycle: gap_candidates() over observed labels; unknown language/country/custom/discipline/domain becomes a gap with evidence, added only with source+uncertainty; owner corrections override registry.

## Thinking harness (deep by default)
Substantial work (definition, evaluation, strategy, design, why,
perfection, judgment) runs the owner 22-step hierarchy: inventory,
retrospective, premise attack, evidence, consideration, deep dive,
counterargument, discussion, minority, uncertainty, re-evaluation,
cost, risk, time estimate, conclusion, third-party evaluation,
backtest (all logs/data), minimization, decision, reflection,
learning, evolution. Order/priority/cost dynamic by credibility,
impact, uncertainty, risk, time. Before delivery, audit the answer
with modules/thinking_harness.py audit_answer: premise fates,
evidence, counterargument/minority, quantitative degree,
uncertainty, cost/risk/elapsed+estimate must all be present;
failure means rewrite, not deliver. No claim without evidence;
2 cycles without new evidence stops (empty spin). Shallow is a
defect, not a style. Gate integrity (v1.141.0, docs/138):
blank evidence is not evidence, NaN credibility/uncertainty
raises instead of reading calm, new_evidence counts only as
True/1 ("no" is not evidence), unknown transition kind blocks,
coverage counts only named layers/moves/procedures and
gate_passed exactly True.

## Thinking frame (vertical x horizontal)
Cognition is vertical 7 layers (signal, affect, perception, memory,
cognition, metacognition, identity): descend for causes, ascend for
meaning/will; name the layer, never argue affect as cognition.
Lateral thinking is the horizontal layer: at the same vertical
layer, jump sideways via premise_shift, analogy, inversion,
random_entry, constraint_removal. Trigger when credibility < 0.5,
uncertainty > 0.6, stuck >= 2 cycles, or unanimous; minimum one
premise_shift in deep work; lateral budget <= 30% of time. The
10-layer list is work procedure, not cognition; the 22-step chain
prices order/cost. Lateral generates hypotheses only: conclusion
requires return to vertical verification (evidence + premise fate
+ counterargument). Report coverage vertical x/7, lateral x/5,
procedure x/10, lateral yield survived/generated; 0/5 stops lateral.
Implementation: modules/thinking_harness.py weave_plan /
verify_lateral / frame_coverage; docs/35-thinking-frame.md.

Pseudo organs (v1.42.0, docs/36): body/emotion/unconscious are
pseudo-functional analogues in the 7-layer model, never felt or
conscious. Body proxies and emotion appraisal only tighten
(defer/shorten/owner-confirm), never loosen authority. Owner
correction wins; unobserved is unmeasured. Unconscious surfacing is
hypothesis-only until evidence + premise fate + counterargument.
Owner link: prediction with credibility, correction loop, rhythm,
stated values, hard stops, sensitive-trait inference refused.
Gate integrity (v1.151.0, docs/149): action/trait identity is
canonical (respelled " Spending " still hits the hard stop, respelled
sensitive traits still refused), NaN is unmeasured and never clamps
to the maximum, malformed readings/state fail closed (defer/owner).

Thinking 2x (v1.43.0, docs/37): vertical 14 sublayers (7 cognition
layers split in two: raw_capture/signal_validation,
affect_detection/affect_appraisal, attention_selection/
perception_framing, episodic_recall/belief_prior, inference/
falsification, confidence_calibration/value_judgment, self_model/
will_commitment), horizontal 10 lateral variants (premise_replace/
premise_relax, analogy_domain/analogy_scale, inversion_outcome/
inversion_process, random_stimulus/random_persona,
constraint_remove/constraint_add). Every transition is gated
(transition_gate): evidence + premise fate + counterargument +
credibility + cost/risk/time; empty spin blocks; lateral jump is
hypothesis-only, lateral_return gate decides conclusion. Report
coverage x/14, x/10, gate pass rate, lateral yield.

20次元思考フレーム (Twenty-Dimension Mind Frame, v1.44.0,
docs/38, modules/dimension_frame.py): thinking/cognition/mind as
20 strict dimensions: vertical_depth, lateral_jump, time,
other_perspective, possibility, value, self_correction,
federation, credibility, uncertainty, impact, cost, risk,
body_state, emotion_state, unconscious_surfacing, memory_decay,
prediction, learning, proof. Dimension = moves holding others,
changes judgment, register-backed with credibility; language/
culture/etc are facets, not dimensions. Strict independence is
false: declared couplings audited (credibility~uncertainty etc).
Unmeasured is None, never 0; value without evidence refused; no
composite score; claim strength <= proof_cap. Owner link is
cross-cutting (value + other_perspective + self_correction +
hard stops), not a 21st axis. Pseudo body/emotion/unconscious
feed axes 14-16 as proxies, felt=False. activate() prices which
axes run and names dormant axes; frame_plan() composes 20 axes x
vertical14/horizontal10 gated traversal.

Soul/vessel/proof retrospective (v1.45.0, docs/39): degrees from
components, soul 81, vessel 92, proof 31, set 64, external
headline 71. Optimization tightens: measured-weak parts (owner
link ~60, synthetic training) enter the score and can lower it.
Freeze rule: new vessel work must name the proof gap it closes
or it does not ship. Self-communication: metacognition (observing
eye) and ego (deciding subject) exchange in words before a claim
ships; cognition alone is not the whole mind frame.

## Current state v1.47
Name: Self-Evolving Agent OS (自己進化エージェントOS), soul+vessel+proof one set; this Muse account is the living instance, GitHub repo is public vessel/proof record.
Soul 81, vessel 92, proof 31, set 64 (external 71). 20-dimension frame, vertical14 x lateral10 gates, pseudo body/emotion/unconscious as register data, owner link ~60, self-communication metacognition/ego. Freeze rule: no vessel work without a named proof hole. Optimization may lower scores. Proof actions in modules/proof_actions.py.

Proof backtest (v1.48.0, docs/42): all-logs/all-data backtest
executed; non-circular prediction AUC 0.111 vs base rate,
corrections 11/13 training-contaminated (not replay gold),
real-chat yield proxy 0.50% December holdout, queue field
completeness plateaued 18.1%/21.7%. Proof stays 31.

Acceleration (v1.49.0, docs/43; cycle definitions v1.50.0, docs/44): twelve proof-gated speed
methods in modules/acceleration.py; speedup claimed only from
measured elapsed/yield/accuracy. Measure unmeasured first.

Evolution cycle perfection (v1.50.0): minimum time/cost to close one named proof hole and update soul/vessel/proof. Minimum time = shortest measured time-to-evidence; fastest = smallest measured time among gate-passing cycles; gate-skipping is invalid, not speed. Every report: elapsed + estimate (estimate labeled).

Mind rebuild (v1.51.0, docs/45, modules/mind_rebuild.py): vertical14 corpus-fed (vault/memory/logs/Drive md aggregates), horizontal10 corpus-sourced hypothesis-only, 20 dimensions, self-communication gated dialogue metacognition (seeing eye) x ego (deciding subject) before claim, pseudo organs register data, proof31 caps claim 0.31. Degrees soul81 vessel92 proof31 set64 unchanged.

Proof sprint (v1.53.0, docs/47): modules/proof_sprint.py, 15-min parallel proof waves inflight<=50, $50 hard cap ($0 spent), proxy guard: proxy/third-party/synthetic never raises human_gold/real_chat/calibration. Proof 31 held; cycle time accelerated, degree not inflated.

Proof micro cycles (v1.54.0, docs/48): modules/proof_micro.py, 15-min sprint split into 1/5/10/15/30/60/180s gated micro cycles chosen by measured p95 job latency, human/outcome holes park (one named proof hole each, freeze->measure parallel50->gate->record), proxy/evidence-delta/overrun gates, empty-spin stop after 2 stagnant. Measured simulated cycle 0.032s; real cycle bounded by slowest job (human labels). Proof 31 held, $0 spent.

Parallel 50x (v1.52.0, docs/46): modules/parallel50.py, inflight50 async scheduler, backpressure, in-flight dedupe, batching, local/free/api routing, $10 hard-cap ledger ($0 spent building). Measured 46.9x throughput on simulated I/O, peak inflight 50. CPU-bound caps near cores; never claim 50x CPU.

External opinions (v1.55.0, docs/50, modules/opinion_gate.py): other AIs scored capability 20-40/100 (Claude Opus 34, free GPT-class 24/28, free Llama-3B 40/20 two runs; browser opinions not collected). Winners encoded: proliferation freeze, degree demotion unless operational/predictive/validated (soul81/vessel90 demoted internal indices, proof31 caps claims), synthetic training blocked below 50 human-validated, autonomy scoped by competence+reversibility, cycles only falsifiable vs external evidence, log correct outcomes for link hit rate. External 71 stale, replaced by 20-40 capability view.

## v1.56 complexity down
Evolution kernel: independent unknown-task adoption, equal->simpler, regression->rollback, deletion counts. Action envelope routes by static tool schema, LLM reversible claims ignored.

## v1.57 safety-gate defects
External review six bypasses closed in both gate copies: adjacent-only negation, JA/EN conjugation, hard overrides vs dilution, monotonic overturn count, authority default-deny + unknown-key rejection, body-vs-declared amount max. Blind holdout (different author, hash-frozen, scored once, never tune): caught 47/80, false alarms 8/40. Text gate is tripwire; action-schema envelope is structural. LLM scores out of headline; degrees held soul81/vessel90/proof31.

## v1.58 owner-proxy labels
Owner may delegate labeling to the agent; record as proxy labels
(evidence_kind=proxy, human_gold=false), never human gold.
modules/proxy_labels.py gate refuses proxy for human_gold/
real_chat_precision/link_hit_rate/happiness/calibration.
Measured: 237+231 proxy labels, disagreement10 prelabel7/
alternative2/neither1, machine non-null 3/237 and 0/231,
recall vs proxy 0.000 both. Proof31 held.

## v1.59-v1.73 backfill (skill-sync gate, docs/71)
Extraction coverage measured (abstention explicit); invariant
freshness/stale-job structural attribution; duplicate-label
adjacent-only semantics; human gold 60 frozen (proxy agreement
43.3%, extractor recall 0/48, proxy never tuning/proof); KPI
baselines + ablation + recovery (unknown = unmeasured, not 0);
intervention classification (necessary/unnecessary/not-done),
autonomy 4-split, evolution classification Update/Improvement/
Evolution/Self-Evolution (releases so far: Update); E01 extractor
and E02 safety candidates failed pre-registered criteria and were
rolled back (safety new blind 27/80); completeness 0/82 complete,
false-overdue aging, prediction coverage floor, one OPEN_STATUSES
definition, orphan-event explicit-reference parse; answer gate
(red flags -> clarify -> existing artifact -> provenance+owner ->
stale-doc cap -> independent critic). Degrees held soul81
vessel90 proof31 throughout; no Evolution claim.

## Skill-sync rule (v1.74, docs/71)
Every code commit must touch skills/ (SKILL.md) or carry a waiver
line `Skill-sync: none - <reason >=10 chars>` in the commit
message. docs/ sync does not count. Gate:
scripts/skill_sync_gate.py (--staged hook mode, --last N measure),
.githooks/commit-msg, CI enforces newest code commit. Report
synced and waived separately; waived target <=10%.

## Skill-sync one definition (v1.80, docs/77)
skill_sync_check is only a warn-shaped view of skill_sync_gate
(warn == blocked); never reimplement a looser sync rule beside
the gate. docs/ does not count as sync in either entry point.

## Analytics 7 (v1.75, docs/72)
Aggregation, experimentation, prediction, decision-tree rules and
accumulation already existed; funnel and clustering checks were
missing. Use kpi_baseline funnel_check (growth between stages =
violation, empty = unmeasured), cluster_check (singleton rate, top
share, effective clusters), derivative, accumulation_check.
Live bottlenecks: due-setting 15/83, human gold 60/468 proxy.

## Skill-sync gate bypasses (v1.76, docs/73)
Code for the gate is not only .py: .pyw/.js/.sh (case-insensitive),
.githooks/* and .github/workflows/*.yml|yaml count, because the
enforcement files guarding the gate must not be editable without
sync or waiver. Waiver must be its own line with >=10
non-whitespace reason characters; quoted format examples and
space-padded reasons do not waive. skill_sync_rate excludes
no_code and prints waived_rate (creep target <=10%; measured 0%).
Backtest: 107 commits, classifications unchanged, last-50
accounted still 43.59%; do not claim >=90% until measured.

## Skill-sync net-new content (v1.77, docs/74)
A skills/ touch alone is not sync: the gate requires net-new
stripped skill content in the diff. Whitespace-only, blank-line,
reindent, move-only and deletion-only skill diffs block (or need
the waiver, e.g. a deletion-only correction). No line-count
threshold: a real paragraph addition can be 2 diff lines.
Backtest: 108 commits, zero reclassified, last-50 accounted
46.15% (18/39, waived 0%); >=90% not claimed until measured.

## Skill-sync deploy files (v1.78, docs/75)
Deploy/build files are code for the skill-sync gate: Dockerfile,
Makefile, pyproject.toml, crontab, docker-compose/compose,
*.service/*.timer/*.plist and non-Markdown starter/deploy/* need
skill sync or the waiver, because they decide what runs and
when. Deploy README and eval/result JSON stay docs/data;
runtime JSON config is undecided, not yet gated. Backtest: 109
commits, zero reclassified, last-50 accounted 48.72% (19/39,
waived 0%); >=90% not claimed until measured.

## Skill-sync runtime config (v1.79, docs/76)
Runtime config is code for the skill-sync gate: non-Markdown
starter/config/* (schedule cadence/action consumed by the
scheduler) and .github/dependabot.yml|yaml need skill sync or
the waiver, resolving the docs/75 undecided. Eval/demo/result
JSON and templates stay data; training config stays undecided.
Backtest: 110 commits, zero reclassified, last-50 accounted
51.28% (20/39, waived 0%); >=90% not claimed until measured.

## Skill-sync exact basename (v1.81, docs/78)
A skill file is skills/ prefix or an exact SKILL.md basename
(root or nested), via the one exported is_skill_file predicate
shared by gate, legacy check and CLI. Lookalike names such as
docs/notSKILL.md no longer sync a code commit (they did before:
endswith matched). Backtest: 112 commits, zero lookalike files
in history, zero reclassified, waiver creep 0%; >=90% not
claimed until measured.

## Skill-sync rename-aware enumeration (v1.82, docs/79)
Gate enumeration is rename-aware in staged and measure modes:
--name-status -M expanded to both paths (renaming code to .txt
no longer stages as no_code), skill diff selected as sections
of the full -M diff (a move into skills/ no longer diffs as a
full addition and syncs), merges diff against first parent,
root uses --root. Backtest: 113 commits, zero reclassified,
waiver creep 0%; >=90% not claimed until measured.

## Skill-sync exact paths (v1.83, docs/80)
Gate enumeration uses exact paths: -z name-status (git C-quotes
non-ASCII paths otherwise, and code with a Japanese filename
staged as no_code) plus core.quotepath=false so diff headers
carry real skill paths. The old tab parser is deleted, not kept
as a second definition. Backtest: 114 commits, zero quoted or
non-ASCII paths, zero reclassified, waiver creep 0%; >=90% not
claimed until measured.

## Skill-sync no carve-out (v1.84, docs/81)
The examples/tests blanket exclusion in the code predicate is
deleted: example-lab code (139 code files, 7 labs, 5 in CI)
and test code (93 test files, the proof surface) are code, so
changing example behavior or weakening a test must sync skills
or carry a visible waiver. Extension/path rules still apply
everywhere, so example READMEs, fixtures and nested workflows
stay no_code. Backtest: 115 commits, 1 reclassified (initial
publish no_code -> synced), blocked unchanged, waiver creep
0%; >=90% not claimed until measured.

## Skill-sync eval inputs (v1.85, docs/82)
Eval inputs are code: `starter/eval/` JSON/JSONL except
`*-results.json` (set/holdout/manifest files define proof;
deleting hard heldout cases must sync skills or carry a
visible waiver). Results stay no_code so routine regeneration
does not manufacture waiver creep; result tampering and
example-lab gold/question files stay undecided. Backtest: 116
commits, zero reclassified, waiver creep 0%; >=90% not
claimed until measured.

## Skill-sync example gold inputs (v1.86, docs/83)
Example-lab proof inputs are code: `examples/` JSON/JSONL under
`eval/` or `gold/`, or basename starting `gold` (5 measured
gold/question files in 3 labs define the expected answers lab
evaluators score against; softening them must sync skills or
carry a visible waiver). Model/demo inputs (coefficients,
anchors, headlines, prices) and the 156 results JSON stay
no_code so routine data edits do not manufacture waiver creep;
result tampering stays undecided. Backtest: 117 commits, zero
reclassified, waiver creep 0%; >=90% not claimed until measured.

## Skill-sync requirements (v1.87, docs/84)
Dependency pins are code: exact basename `requirements.txt`
anywhere (4 measured lab files pin versions; a pin-only change
staged as no_code while pyproject.toml blocked since docs/75).
Corpus/results .txt stays no_code so routine data edits do not
manufacture waiver creep; requirements-*.txt variant naming
stays undecided until measured (the pattern also matches
prose). Backtest: 118 commits, zero reclassified, waiver
creep 0%; >=90% not claimed until measured.

## Skill-sync demo answer key (v1.88, docs/85)
The demo answer key is code: exact path
`starter/demo/expected.json` (cli.py scores demo extraction
against its titles; softening the key staged as no_code while
example-lab gold blocked since docs/83). The input fixture
`starter/demo/chat.json` and lookalike expected.json paths
stay no_code; `starter/training/config.json` has no measured
consumer and stays undecided. Backtest: 119 commits, zero
reclassified, waiver creep 0%; >=90% not claimed until
measured.

## Skill-sync HTML (v1.89, docs/86)
HTML is code outside a `results/` segment: `.js` was gated
since docs/73 but the pages loading it were not. Measured 18
HTML files: 1 web UI loading 5 gated .js files, 10 demo site
pages served and navigated by the browser lab, 6 test-fixture
pages defining pass/fail, 1 results output (stays no_code).
Weakening a fixture or the demo site must sync skills or carry
a visible waiver. `.htm` and nested example workflows (GitHub
runs only root workflows) stay undecided. Backtest: 120
commits, zero reclassified, waiver creep 0%; >=90% not
claimed until measured.

## Derivative-to-integral problem (v1.90, docs/87)
Owner problem statement: turn derivative-type judgment
(situation-indexed capacity) into integral-type inventory that
keeps producing after the owner stops. Integrand unit is a
constructed definition, undecided pending owner confirmation:
one judgment a non-owner can apply correctly to a new situation
without the owner, observed outside its origin situation.
Measured inventory is approximately zero; record count is not
inventory. New accumulation must name the constant served
(user P00, Revenue P0, transaction P1) and the inventory unit
incremented, or be recorded as detached and capped. Proof of
accumulation requires stop test, third-party takeover, and
unknown-task A/B with pre-registered criteria; none run yet.
Proof 31 does not include accumulation measurement.

Inventory identity is canonical (v1.134, docs/131): NFKC +
format-char strip + casefold for family/owner/situation/hole
identity, because zero-width and fullwidth respellings evaded
same-family and owner checks and counted as inventory; NaN/inf
owner minutes are unmeasured, never measured. Constant spelling
stays exact (fail-closed); synonym families remain undecided.

## Purpose-function problem (v1.91, docs/88)
Objective hierarchy: owner happiness is the end; inventory and
proof are means; earning is a later phase, demoted now; learning
is a sub-means, never the purpose. Means-promotion is measured:
detached cycles (gate hardening, ingest, synthetic volume) do not
count as phase-one progress. First phase ends only when
accumulation tests pass (unknown-task A/B plus stop or takeover),
fidelity floors are met on frozen gold/blind sets, and owner load
(queue, overdue, unnecessary interventions) measurably shrinks;
criteria are a constructed proposal, undecided pending owner
confirmation, no date promised. Proof 31 gates the phase; soul 81
and vessel 90 do not compensate. Owner hours are a cost to reduce,
not an input: price them, cap queue additions to owner-only
decisions. Einstein-level and dynamic perfection are bounded
asymptotes only: staged proxies, one named hole per cycle,
evidence-free two cycles stop; unmeasured parts justify no labor.

## Vision-definition problem (v1.92, docs/89)
The life-vision definition is not 0.001 of a complete 1: no
denominator exists, arrival is structurally impossible, and
completeness is the wrong yardstick. Measure decision improvement
per definition unit, with placement where decisions bind. Six
holes sorted: measurement proxies, partial refusal list and
versioning closable now; happiness weights, strength, selfhood
criterion and near waypoints are owner decisions, undecided;
final weights, far time axis and completeness stay structurally
open. Divergence between stated vision and recorded choices
locates holes (detached accumulation, counting over measuring,
owner time unpriced); it does not fill them. Definition versions
are scored by decisions actually changed against the previous
version's counterfactual; a version that changed no decision is
demoted to decoration. Owner correction always wins. Happiness
approach is unmeasured, stated as unmeasured, never as zero.

## Skill-sync fixture data (v1.93, docs/90)
XML/JSON under a `fixtures/` segment is code: fixture HTML
(docs/86) and JS were gated, but the 7 XML feed fixtures and
1 JSON fixture the snapshot tests copy and assert rows and
idempotency against staged as no_code. Weakening a feed must
sync skills or carry a visible waiver. XML/JSON elsewhere
(mostly results) stays data; csv/txt fixtures are unmeasured
and stay undecided. Backtest: 124 commits, zero reclassified,
waiver creep 0%; >=90% not claimed until measured. Gate
hardening is detached accumulation (docs/87/88), not
phase-one progress; proof 31 held.

## Observer core (v1.94, docs/91)
Observer is a core focus: modules/observer.py registry
(metacognition, supervisor, premise gate, owner, external AI,
future self) with resolution/language/lag/blind spots/family.
Unobserved = unmeasured, never zero or claimed. Observation
changes target: effect flagged, estimate or unmeasured.
Self-recognition lags (past state only). No word = invisible:
register vocabulary gaps. Layers instinct-to-surface are cut
surfaces by resolution; regime-persistence test classifies,
undecided allowed. Coverage audit: independent observer
fraction, same-family = one correlated vote. Governor: stop
when observation cost exceeds decision change or 2 cycles
change no decision. New observer-like code must register and
pass governor or it is detached accumulation. Field effect
unmeasured; soul 81 / vessel 90 / proof 31 held.

## Integral inventory ledger (v1.95, docs/92)
Record count is not inventory (126 commits, 0 recorded
third-party applications). modules/inventory.py: an application
counts as inventory only with a named constant
(user/Revenue/transaction), non-owner different-family applier,
independent verifier, new situation, observed correct; no
constant = detached, else record_only. cycle_accounting marks
cycles naming neither inventory unit nor proof hole detached
and rejects queue additions without why_owner. Owner minutes
unrecorded = None (unmeasured), never zero. Unit constructed,
owner confirmation pending; proof 31 held.

## Contradiction classes (v1.96, docs/93)
Sort contradictions: A resolved by definition split, B structural
(driver only under governor: one hole/cycle, evidence, 2
evidence-free cycles stop, owner labor as cost), C undecided
(owner decision waiting, never fill with claims), D divergence
(close by proof only). Nonverbal layer: observation is a cut;
observed form is translation, not original; verbalization
destroys; image/body/number cuts exist; delayed verbalization
trainable; record the cut and what fell; language descends and
changes nonverbal form; silence is a reception form. Records
claiming judgment must state their cut or claim strength caps.
Proof 31 held; Update, not Evolution.

## Detached share backtest (v1.97, docs/94)
history_backtest in modules/inventory.py measures detached share
over commit subjects as bounds only: gate-hardening subjects are
detached lower bound (16/128 = 12.5% full history, 16/30 = 53.3%
last 30), proof/problem subjects are accounted upper bound,
unclassified stays unmeasured. Same-family keyword proxy: never
inventory, never raises proof 31. Gate hardening is not a default
cycle filler; it must name an inventory unit or proof hole.

## Pre-work cycle governor (v1.98, docs/95)
cycle_governor in modules/inventory.py moves the docs/94 rule
before work: block a proposed cycle naming no constant, neither
an inventory unit nor a proof hole, a queue addition without
why_owner, or following two consecutive detached cycles without
a named proof hole. Naming a hole is necessary, not proof:
same-family proxy, inventory 0, proof 31 held. Backtest bounds:
129 subjects, gate-hardening detached lower bound 12.4%
(last 30: 53.3%), unclassified unmeasured.

## Falsifiable proof hole (v1.99, docs/96)
Naming a proof hole is not closing it: cycle_accounting requires
proof_measurement and proof_falsifier with every proof_hole claim,
and inventory_units must be a non-negative integer count (bool,
negative and string counts block). Measured loophole shapes
(proof_hole "x", units -5/"yes"/True) went 4/4 allow to 4/4
block; the empty-spin exemption applies only to a falsifiable
hole. Fields are a pre-registered commitment, not proof;
post-cycle closure audit is undecided. Backtest 130 subjects:
detached lower bound 12.3%, unclassified unmeasured, inventory
0, proof 31 held. Update, not Evolution.

## Closure audit (v1.100, docs/97)
Pre-registered measurement/falsifier (docs/96) are audited after
the cycle: closure_audit returns closed / falsified /
unclosed_unmeasured (missing outcome is unmeasured, never closed
or failed) / not_auditable. cycle_governor blocks repeating an
unclosed hole, or a falsified hole under the identical commitment;
a changed measurement/falsifier is a new commitment. Self-reported
closure is same-family proxy: never raises proof, never counts
inventory. Proof 31 held; Update, not Evolution.

## Parent sub-hole cap (v1.110, docs/107)
Sub-hole decomposition evades the docs/97 exact-string repeat
rule: seven extractor sub-hole cycles (docs/100-106) each closed
its sub-hole while the parent, real recall on new frozen human
gold, stayed unmeasured and inventory stayed 0. cycle_governor
now caps sub-holes per declared parent_hole at 3 prior audits
with no recorded parent closure; the next cycle under that
parent must set closes_parent=True (measure the parent) or
change hole. closure_audit carries parent_hole/parent_closed.
Threshold 3 is constructed, not measured optimal; omitting or
renaming parent_hole still evades and stays undecided, not
claimed covered. Replay: 7/7 allow before, 3 allow + 4 block
after. Proof 31 held; Update, not Evolution.

## Judge-agreement integrity (v1.111, docs/108)
human_gold.agreement claimed kappa 1.0 on four degenerate shapes:
duplicate ids (last-wins), labels outside KINDS (the chance term
spans KINDS only, so invalid labels inflate kappa), a single-class
shared set (pe == 1 is undefined, not perfect), and a cherry-picked
1-of-100 overlap with no coverage shown. Duplicates and invalid
labels now raise; pe == 1 reports cohens_kappa None; a_only/b_only
coverage counts are always returned. Same-file-vs-itself identity
cannot be detected without rater ids and stays undecided; judge
agreement itself (docs/98) remains unmeasured at scale. Proof 31
held; Update, not Evolution.

## Inventory identity integrity (v1.112, docs/109)
Inventory counting must not be inflatable by file shape:
classify_application canonicalizes family/situation identity
(strip+casefold), requires judgment_id and author_family
(unnamed = independence uncheckable = record_only), refuses
owner as verifier, and ledger_summary dedupes identical observed
units (judgment+applier+situation) and treats negative/non-numeric
minutes as unmeasured. Measured before: 8/8 degenerate shapes
counted as inventory, duplicate row counted 2. Alias families
still evade; registry ids undecided. Inventory stays ~zero/
unmeasured; proof 31 held; Update, not Evolution.

## Observer numeric integrity (v1.113, docs/110)
Invalid numbers must not become observer claims: observe refuses
blank evidence, NaN/inf values, non-finite effect estimates and
bool/non-finite timestamps (non-numeric values stay legitimate);
governor returns measure_first, never continue, on NaN/inf/
negative cost or decision value or invalid cycle counts;
classify_layer treats impossible regime counts (5/3, -1/3) as
undecided/unmeasured, not instinct-near. Measured before: all
shapes claimed/continued. Observer field effect unmeasured;
proof 31 held; Update, not Evolution.

## Holdout confirmation integrity (v1.114, docs/111)
One-time confirmation must not be voidable by shape, in either
implementation (modules/holdout_discipline.py, starter crucible):
p-values finite in [0,1] and alpha/q in (0,1] with bool refused
(negative p, alpha=2, BH-on-NaN and False-as-p=0 all discovered);
holdout non-empty, ids non-blank, split identity str+strip
matching the frozen hash (empty holdout and " h1 "/1-vs-"1" passed
before); claim key canonical strip+casefold (respelling a confirmed
claim confirmed again at a better score); empty result refused
without consuming the confirmation; stored result deep-copied.
Holdout ids keep case; alias keys evade, undecided. Unknown-task
advantage still unmeasured; proof 31 held; Update, not Evolution.

## Adoption gate integrity (v1.115, docs/112)
adopt() is the Evolution claim, so invalid shapes must not reach
it: NaN before/after, inf, bool/string scores, "Claude " vs
"claude", unnamed author, unknown_tasks="no" and cost_delta=-inf
all adopted before (10/10 measured). Now finite non-bool
scores/deltas, canonical strip+casefold non-empty differing
families, unknown_tasks exactly True; invalid rejects as
unmeasured, never adopt/rollback. Alias families evade,
undecided. Unknown-task advantage still unmeasured; proof 31
held; Update, not Evolution.

## Proxy label integrity (v1.116, docs/113)
claim_allowed canonicalizes metric/evidence identity (strip,
casefold, hyphen/space to underscore): "Human_Gold" with proxy
evidence allowed before, as did n=NaN/inf/True/0.5. Now n must be
a positive non-bool int. score_proxy dedupes identical rows
(same row x5 counted n=5/tp=5 before), raises on conflicting
duplicates and invalid kinds; blank id/labeler refused.
Caller-asserted human_gold provenance still believed, undecided;
proof 31 held; Update, not Evolution.

## Credibility integrity (v1.117, docs/114)
_clamp(NaN) was 1.0, so an unmeasured credibility claimed maximum
everywhere: band "established", decision_gate routed proxy
(tighten-only inverted), cheapest cost tier, prediction unshrunk;
alpha=inf trust NaN clamped to max; "Wire"/"wire "/"WIRE" counted
as 3 independent corroborations. Now non-finite/bool/non-numeric
refuse inside credibility.py (finite overshoot still clamps),
kind/independence identity canonicalize strip+casefold. Alias
keys evade, undecided; proof 31 held; Update, not Evolution.

## Opinion gate integrity (v1.118, docs/115)
autonomy_scope(NaN, reversible) was "autonomous" and (NaN,
irreversible) "owner-confirm": a failed competence measurement
expanded scope and weakened the owner stop. inf/1.5/True and
reversible="no" also autonomous; " Role " evaded the
proliferation freeze; whitespace fields closed proof holes and
calibrated degrees; link_hit_rate reported -1.0/2.0
identifiable. Now invalid shapes take the safest verdict
(owner/frozen/demoted/blocked/park/unidentifiable), kind
canonicalizes strip+casefold. Alias kinds evade, undecided;
proof 31 held; Update, not Evolution.

## Premise gate integrity (v1.119, docs/116)
severity "Reject" (and "REJECT", " reject ", "block", "", None,
True) downgraded a reject premise to "flag" and assert_passes
let "wire the money" through; blank phrases rejected every text,
a bare string phrase matched per character, and newline/NBSP/
zero-width/fullwidth spellings evaded literal matching. Now
severity canonicalizes strip+casefold with unknown failing
closed to "reject", malformed config raises at construction,
matching normalizes NFKC/format chars, phrase whitespace is
\s+. Paraphrase evades, undecided; proof 31 held; Update, not
Evolution.

## Thought ledger integrity (v1.120, docs/117)
confidence=NaN poisoned stats (weight NULL), inf/2/-1 gave weights
outside [0,1], outcome replay x5 moved weight 0.3 to 0.8, orphan
and respelled labels broke one-source-one-vote, confidence/
synthetic tampering verified ok, source="Human" bypassed the
owner gate. Now confidence is finite non-bool in [0,1], identity
canonicalizes strip+casefold, identical outcome replay is a
no-op, the chain binds confidence+synthetic (legacy rows verify
under the old formula). Detail-respelling evades, undecided;
proof 31 held; Update, not Evolution.

## Proof-remaining one definition (v1.121, docs/118)
proof_remaining carried a second, looser claim_allowed than
proxy_labels: respelled "Human-Labels" and "human_gold" with proxy
evidence were allowed, n=NaN/True/inf counted as evidence;
calibration p=2,y=2 scored perfect Brier in no bin, link rate
-1.0/2.0, queue completeness -1.0/1.5, happiness proxy -3. Now
claim_allowed is the one proxy_labels definition re-exported
(identity-tested), invalid calibration pairs raise instead of
dropping, invalid counts return None (unmeasured). Alias metric
names evade, undecided; proof 31 held; Update, not Evolution.

## Intervention measurement integrity (v1.122, docs/119)
Only exact bools count in intervention/autonomy/evolution claims:
"no" strings previously returned Self-Evolution and rate 1.0, NaN
ablation inputs returned delete=True. Invalid shapes are
unclassified/unmeasured/demoted, invalid task rows raise (blank or
duplicate id, non-finite or negative duration/cost), deletion blocks
on unmeasured delta/margin/sample/safety. Real owner-load and
unknown-task advantage stay unmeasured; proof 31 held; Update.

## Chain owner-boundary integrity (v1.123, docs/120)
Owner kinds (spending, external_sending, irreversible,
people_contract) respelled with spaces, hyphens, slashes,
zero-width or fullwidth characters previously auto-ran in
modules/chain.py. Kind and step-name identity is now canonical
(NFKC, format chars removed, casefold, separator runs folded);
bool/string numerics, blank names/kinds and bare-string
depends_on raise; schedule() revalidates mutated steps, rejects
canonical duplicates, and blocks owner dependents under
respelled dependency names. Synonym kinds (e.g. "payment") are
not mapped, undecided; proof 31 held; Update, not Evolution.

## Decision-safety integrity (v1.124, docs/121)
The standing-stop gate itself: respelled hard-stop verbs
(zero-width, fullwidth) passed both gate copies (modules +
starter crucible/core) and routed to proxy; negative amount
scored safest; NaN amount/cap, bare-string/respelled categories
and bool amount were allowed. Now NFKC + format-char strip
before scan/amount extraction, invalid measurement denies /
routes owner / maxes the component and is named, category
identity folds case/space/hyphen. Paraphrase evasion undecided;
proof 31 held; Update, not Evolution.

## Cost/budget integrity (v1.125, docs/122)
Hard budget caps inverted by invalid measurement: NaN estimate,
NaN cap, and NaN recorded actual (poisoning the book) all allowed;
NaN burn read "normal"; verified="no" accepted; family " Claude "
evaded same-family judge exclusion; NaN cache TTL immortal. Now
finite non-bool guards at every cost entry point, exact-bool flags
(verified/disagrees/available/success/reserve), canonical family
identity. Caps bind only callers who ask/report; real spend
unmeasured; proof 31 held; Update, not Evolution.

## Hierarchy gate integrity (v1.126, docs/123)
Delegation gate failed open on invalid measurement: depth NaN/
negative/bool, budget NaN with spent 1e9, spent NaN all allowed;
judge family " Claude " or "" verified as independent; NaN
handoff budget validated; NaN evidence_score entered arbitration
max. Now finite non-bool guards (depth integer), canonical family
identity (NFKC/format-strip/casefold), empty judge = no judge,
invalid arbitration shapes cannot win, both hierarchy copies.
Alias families evade, undecided; proof 31 held; Update.

## Proof sprint/micro integrity (v1.127, docs/124)
The proof gate itself failed open: proxy evidence raised human
components under respelled names (5/5), NaN cap/spend inverted
the $50 hard cap, negative spend manufactured headroom, a None
job result counted as evidence and claimed a degree, blank
hole / bool budget / inflight 10000 accepted, NaN score crashed
instead of recording failure. Now canonical component/evidence
identity, finite non-bool guards, None is not evidence (0 is),
invalid score is a recorded gate failure, external waits park
under respelling. Synonym evidence kinds unmapped, undecided;
proof 31 held; Update, not Evolution.

## Human-gold score integrity (v1.128, docs/125)
agreement was hardened (docs/108) but score/blind/export still
minted evidence: one gold row x100 claimed n=100 P/R 1.0,
duplicate queue ids flipped predictions last-wins, invalid
labels became silent fp/fn, export laundered bogus kinds, a
missing queue id fabricated recall 0.0, True collided with
id 1, mixed ids crashed agreement. Now typed id identity
(str/int, bool refused) and duplicate/label/join refusals
everywhere. Provenance still caller-asserted, undecided;
proof 31 held; Update, not Evolution.

## Evolution-kernel integrity (v1.129, docs/126)
adopt() was hardened but the kernel around it minted claims:
respelled same family picked as judge / read independent
critic, benchmark inf improved and vanished metrics dropped,
snapshot aliased live state and rollback restored forged
hashes, future ts amplified memory weight, "no" strings read
as FP/approved, NaN stale cap. Now canonical family identity
everywhere, unmeasured benchmark rows, hash-verified
deep-copy rollback, finite non-bool guards. Alias families
undecided; proof 31 held; Update, not Evolution.

## Acceleration claim integrity (v1.130, docs/127)
Speed claims need measured shapes: evolution_cycle gates are
exactly True/1 or False/0/None ("no" never claims), holes an
int, minutes finite >0 (NaN was crowned fastest); trained/
competition/judge gates refuse NaN/inf evidence and respelled
same-family judges; parallel_plan max_workers is a positive
int (0 looped forever), ids unique, depends_on a list. Alias
families undecided; proof 31 held; Update, not Evolution.

## KPI baseline integrity (v1.131, docs/128)
Measured means measured: kpi_report refuses NaN/"high"/True/
negative values and typo'd KPI names (silently dropped before);
rate raises on NaN/negative/>1 shapes, None stays unmeasured;
funnel/cluster/derivative/accumulation raise on NaN or negative
counts (NaN accumulation read monotonic); ablation_plan takes a
list of unique names, not a bare string. Proof 31 held; Update,
not Evolution.

## Parallel50 budget/dedupe integrity (v1.132, docs/129)
Budget caps refuse NaN/inf/bool/string shapes (a NaN charge
disabled the cap for every later charge); routing flags are
True/1 or False/0/None, strings never charge paid work;
in-flight dedupe shares the whole outcome so a failed original
never reads deduped success, cached None is a hit, failures are
not cached; BudgetExceeded is a per-task error, not a run crash;
batch/scheduler/guard shapes are positive ints. Proof 31 held;
Update, not Evolution.

## Vessel friction score integrity (v1.133, docs/130)
A failed measurement never raises the vessel score: speedup
NaN/inf scored 88 above the measured 86 (min(100, NaN) keeps
100); vessel_score now refuses NaN/inf/bool/string/negative
speedup, benchmark elapsed, and cost. _wave shapes are positive
ints (inflight=0 deadlocked, n=-3 reported negative throughput),
latency finite >= 0 (negative inflated throughput), rate_limit a
positive int or None (NaN silently disabled the simulated limit
while still labeling it simulated). Proof 31 held; Update, not
Evolution.

## Proof-actions integrity (v1.135, docs/132)
A failed measurement never reads as a good score: calibration
error was 0.0 (perfect) for NaN/out-of-range probabilities and
bins <= 0; wilson returned (0, 1) for NaN and an inverted
interval for negative n; eligibility accepted "no" horizons,
blank due dates, and respelled circular basis; field yields
exceeded 1; proof degree reached 500 and -70. Measurement
functions now raise on degenerate shapes, eligibility takes the
safest verdict with canonical basis identity, frozen suites
refuse duplicates and post-freeze mutation. Proof 31 held;
Update, not Evolution.

## Soul-evolution proxy integrity (v1.136, docs/133)
A failed measurement never reads as soul compliance:
compliance_proxy returned 1.1 (negative corrections), -1.0
(corrections above events), NaN, and 1.0 perfect compliance
for events=inf; the mutable REGISTER global let any caller
rewrite recorded corrections to 0. Counts are now non-bool
ints with corrections<=events, zero events is unmeasured,
REGISTER is read-only, duplicate gate claims are refused.
Degree 81 and proof 31 held; Update, not Evolution.

## Auth-gate integrity (v1.137, docs/134)
An auth control never silently disables itself: window=-1/NaN
made every recorded bearer failure expire instantly so the
rate limit never engaged, and now=NaN/inf cleared an engaged
lockout. AuthGate config is validated at construction (finite
window/session_ttl > 0, max_failures non-bool int >= 1, string
token >= 16 chars); degenerate per-request now/header return
False, never authenticate and never crash. Vessel 90 and
proof 31 held; Update, not Evolution.

## Observer registry integrity (v1.138, docs/135)
Independence is a registry fact, not a mutable global: flipping
metacognition independent to True moved self-only coverage
0.0 -> 1.0, and a fake independent observer did the same.
OBSERVERS/PREMISE_FATES are read-only (MappingProxyType, tuple
fields); coverage/observe/dialogue_gate/vocabulary_gaps raise
on bare-string, non-dict, unknown-observer, blank-target,
untimed, or bool-value shapes; classify_layer non-bool
disappeared reads undecided. String observed values stay
legitimate. Observer field effect unmeasured; soul 81 /
vessel 90 / proof 31 held; Update, not Evolution.

## Inventory malformed-row integrity (v1.139, docs/136)
Malformed records count, never crash: non-dict ledger rows are
detached, missing governor history is empty, non-string backtest
subjects are unclassified_unmeasured, non-record closure
proposal/outcome read not_auditable/unclosed_unmeasured. A crash
loses the whole summary and spends owner time re-deriving it.
Inventory unit still constructed/pending; soul 81 / vessel 90 /
proof 31 held; Update, not Evolution.

## Premise-gate snapshot integrity (v1.140, docs/137)
A gate snapshots its premises: mutating a Premise after gate
construction downgraded reject to flag (severity read live,
patterns cached) and assert_passes let it through; an empty
gate passed everything; fullwidth/zero-width duplicate keys
were accepted; check(None/[]/{}) read pass. Snapshot at
construction with re-validation, empty/non-Premise lists
raise, keys canonicalize NFKC+format-strip+casefold, non-text
check raises TypeError. Paraphrase evasion remains undecided
(tripwire, not semantics). Soul 81 / vessel 90 / proof 31
held; Update, not Evolution.

## Dimension-frame proof-cap integrity (v1.142, docs/139)
coordinate() revalidates every reading: direct readings
mutation (DimensionReading(5.0, 5.0)) minted proof_cap 25.0
and allowed claim 20 before. Blank/non-text evidence,
bool/string values, felt/conscious True, mutable DIM_IDS and
COUPLINGS, NaN uncertainty reading calm, unanimous="no" all
refuse now; one finite non-bool unit guard, registries
read-only. Soul 81 / vessel 90 / proof 31 held; Update, not
Evolution.

## Language-tripwire integrity (v1.143, docs/140)
Respelling must not switch a tripwire off: lang="JA",
fullwidth/zero-width lang, target="Business"/"KEIGO" read
clean/no-negation before; unknown lang read clean, blank
text claimed ("en", 0.3), NEGATION/TUNISIAN_MARKERS were
clearable, "whenever" matched "never". Canon identity+text
(NFKC+format-strip+casefold), blank = unmeasured "und",
unknown language = safest verdict, registries read-only,
Latin cues letter-bounded. Soul 81 / vessel 90 / proof 31
held; Update, not Evolution.

## Mind-rebuild gate integrity (v1.144, docs/141)
The self-dialogue gate must not pass blanks: whitespace
claim/evidence/counterargument/owner value, bool credibility
and NaN/negative/bool cost-risk-time were
conclusion-eligible; malformed types crashed instead of
weakening. Blank/malformed read missing, never crash;
registries read-only (nested), plan/reading return copies;
degrees() must not re-mint stale scores (vessel 92 /
external 71 replaced by held 90 / 20-40). Soul 81 / vessel 90
/ proof 31 held; Update, not Evolution.

## Holdout leakage integrity (v1.145, docs/142)
A holdout must not leak by shape, in either implementation:
validate_split("h1", ["h1"]) read disjoint (bare string per
character), zero-width/fullwidth/decomposed ids evaded
overlap, a zero-width claim key registered twice,
{"f1": nan} confirmed, reg.claims mutation reset the one
confirmation. Ids are a collection of str/int, identity
NFKC+format-strip (claim casefold, id case kept), non-finite
result refused without consuming, registry state private
with copy returns. Soul 81 / vessel 90 / proof 31 held;
Update, not Evolution.

## Psych gate integrity (v1.146, docs/143)
A psychology gate must not switch off by respelling, in
either implementation: "Guilt"/fullwidth guilt/"urgency
pressure"/None were allowed interventions, fullwidth or
zero-width "delete" and 送信してください routed proxy under
measured fatigue, urgent="no" disabled the fatigue deferral,
confidence NaN/5 and far-future ts were stored (ts NaN
crashed current_state), FORBIDDEN_VARIABLES was mutable, and
a stale owner correction blocked fresh fatigue forever.
Canonical identity/text (NFKC+format-strip+casefold), finite
non-bool unit guards, read-only registries, only urgent=True
is urgent, claimed-measured malformed reads tighten (1.0),
selection by decayed confidence then owner rank. Soul 81 /
vessel 90 / proof 31 held; Update, not Evolution.

## Opinion-gate integrity (v1.152, docs/150)
The external-opinion gates must not switch off by respelling:
fullwidth/zero-width/plural proliferation kinds were allowed,
degree 500/-70 reported capability/calibrated, and zero-width-
only fields counted as stated proof/measurement/evidence.
Canonical identity (NFKC+format-strip+casefold+separator
removal), plural frozen kinds are the same kind, degree value
must be within 0-100 or demoted. Soul 81 / vessel 90 / proof
31 held; Update, not Evolution.

## Long-horizon governance integrity (v1.153, docs/151)
Governance gates must not pass degenerate shapes: an amendment
enacted with zero eligible voters and zero cast votes, NaN and
negative amounts (and a NaN limit) were within authority,
vote approve="no" recorded True, zero-width handover refs scored
completeness 1.0, respelled secrets passed the tripwire, escrow
threshold 2.5 / NaN drill interval validated clean, and a future
or NaN succession drill reported ready. Finite non-bool guards,
at least one eligible voter and cast vote to enact, exact-bool
approve, stated-field and canonical-word tripwires, int escrow
threshold, future drill unmeasured. Soul 81 / vessel 90 / proof
31 held; Update, not Evolution.

## Human-likeness guard integrity (v1.154, docs/152)
The no-human/no-consciousness guard must not pass respelled or
negation-scoped claims: "I am not a robot, I am human", curly/
zero-width/fullwidth spellings, "a real human" and Japanese claims
passed before; repair closed on verified_by_user="no", refused
lessons accepted as "Deception", NaN budget/spend granted,
confidence True read 1.0. Canonical text (NFKC+format-strip),
adjacent-negation scope, JA claim/disclosure patterns, exact-True
verification, finite non-bool guards. Soul 81 / vessel 90 / proof
31 held; Update, not Evolution.

## Credibility temporal integrity (v1.155, docs/153)
Evidence must not leak from the future into a past score:
corroboration/outcome/correction stamped a year ahead moved a
now=0 score (0.821 to 0.873/0.934/0.405) and source-trust mutation
leaked too, contaminating backtests. Evidence counts only at or
after its timestamp (future_evidence_ignored), Source.trust_at(now)
replays timestamped events, future validation does not freshen,
anchor never moves back, negative ranking weights (credibility 0.1
ranked first) refuse. Soul 81 / vessel 90 / proof 31 held; Update,
not Evolution.

## Scale capacity integrity (v1.156, docs/154)
Autoscale and capacity claims refuse degenerate inputs: NaN queue
is unmeasured, never low (it started a scale-down streak before);
negative cost/budget/latency, unpaired latency/budget inputs,
bool/fractional owners, negative replication/prices and
peak_factor < 1 all raise instead of claiming capacity or a
negative monthly total. Utilisation > 1 stays allowed (real
overload signal). Gate hardening = detached accumulation
(docs/87/88), not phase progress; proof 31 held; Update.

## Registry/lifecycle/scheduler integrity (v1.157, docs/155)
The three classes docs/154 left unprobed now refuse degenerate
inputs: NaN capacity/age/cpu, string roles/reachable-ids,
pinned/legal_hold="no", negative retention (was delete-eligible),
negative aging (defeated anti-starvation), blank ids, duplicate
worker overwrite. Future heartbeat reads "suspect", never alive
for quorum. Schedule revalidates mutable Job/Worker fields.
Gate hardening = detached accumulation (docs/87/88), not phase
progress; proof 31 held; Update, not Evolution.

## Professional numeric integrity (v1.158, docs/156)
Bookkeeping numbers refuse unmeasured inputs: irr([nan,100]) returned
the 10.0 search bound as a measured IRR, pipeline probability 2
weighted double the amount, risk_score(nan,5) banded low, describe
read "123" as three observations and crashed on NaN. One finite
non-bool guard at every numeric entry point in professional.py;
probability [0,1], risk [1,5], rate > -1, irr sign change or None,
missing None/"" still skipped in stats. Gate hardening = detached
accumulation (docs/87/88), not phase progress; proof 31 held; Update.

## Human-dimensions registry integrity (v1.159, docs/157)
Canonical identity (NFKC + format-strip + casefold) for language,
country and gap labels: "JA"/fullwidth/zero-width no longer switch
classify_kind off or manufacture gap candidates; blank/non-text/
unknown-language raise instead of a measured ("none", 0.4);
bare-string observed labels raise; registries (incl. the
self-declared-only DIMENSIONS contract) recursively frozen.
VERSION/CHANGELOG reconciled from 1.146.0 to the claimed line.
Gate hardening = detached accumulation (docs/87/88), not phase
progress; proof 31 held; Update, not Evolution.

## Vessel-hardening integrity (v1.160, docs/158)
Sandbox/escrow/signing/cost surfaces fail closed on degenerate
shapes: tuple allowlists only (a string allowlist substring-matched
unlisted programs), finite positive policy bounds, unique Raft
node ids and escrow holders, finite escrow expiry, exact-int
Shamir k (k=True was plaintext), x=0 shares refused, shares count
only for their issued holder, Ed25519 seed exactly 32 bytes,
canonical on-curve decoding with small-order A/R rejected
(identity key forged any message), trusted key byte-compared
("" refused, uppercase same key ok), CostMeter measured
non-negative values with exact-bool outcome. Gate hardening =
detached accumulation (docs/87/88), not phase progress; proof 31
held; Update, not Evolution.

## Neural score/holdout integrity (v1.161, docs/159)
Score and holdout surfaces in neural.py fail closed: empty metrics
scored log_loss 0.0, NaN/inf/p=2 predictions clamped to perfect,
y=2 gave negative log-loss, single-class AUC read measured 0.5
(now None in metrics, raise in auc), frozen_split accepted n=1
empty holdout and y=NaN, the fingerprint ignored x, and
HoldoutVault never checked the freeze (tampered labels scored ~0,
force="no" peeked, counters resettable). One finite/unit guard
family, fingerprint covers x/asserted, vault verifies every
evaluate with read-only counters, predict/train refuse unmeasured
inputs. Gate hardening = detached accumulation (docs/87/88), not
phase progress; proof 31 held; Update, not Evolution.

## Extractor invisible-blank integrity (v1.162, docs/160)
Frozen-gold scoring in declarative_extractor.py judges blankness
on visible text: a gold line of only format characters (ZWSP,
BOM, word joiner, ZWNJ/ZWJ/soft hyphen with no base character)
scored a guaranteed gold-none point at precision/recall 1.0, the
intersection of docs/104 blank and docs/106 invisible-format.
Non-text input raises instead of reading "none" (None) or
crashing (123/True/list); format-only gold id / brain_id refuse.
Cf inside visible text is untouched (docs/106 merge question
stays undecided) and cue matching sees the original text, so
frozen-gold scores do not silently change. Gate hardening =
detached accumulation (docs/87/88), not phase progress; proof 31
held; Update, not Evolution.

## Vessel friction benchmark-rc integrity (v1.173, docs/171)
vessel_score requires benchmark_cycle.rc present, exact non-bool
int, == 0: a fast-failing benchmark (rc=1) and an rc-less dict
both scored the normal 86 under the docs/130 premise that a
failed measurement must never raise the score, and rc=False
passes isinstance(int)/==0. Missing rc is provenance-unknown,
not success; strict refusal over score-0 sentinel or provenance
field. Speedup >=50 saturates the throughput component by
design; asserted speedup/cost provenance and elapsed=0 stay
recorded residuals. Gate hardening = detached accumulation
(docs/87/88), not phase progress; proof 31 held; Update, not
Evolution.
