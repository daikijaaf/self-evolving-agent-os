## 1.173.0
- Vessel friction benchmark-rc integrity (docs/171):
  vessel_score never read benchmark_cycle.rc, so a fast-failing
  benchmark (rc=1, elapsed 0.01) and an rc-less dict both scored
  the normal 86, and the tests pinned rc-less as success.
  rc must now be present, exact non-bool int, == 0 (rc=False
  passes isinstance/==0), else ValueError. Normal dict still 86,
  live measure() rc 0 score 86; no in-repo consumer existed.
  Speedup >=50 component saturation and asserted cost/elapsed=0
  stay recorded residuals. Claude commanded in 2 rounds; round-1
  speedup falsifier/proof-32 and round-2 invented API shape
  failed execution verification; the verified subset was
  implemented. Degrees held soul 81 / vessel 90 / proof 31;
  detached gate hardening, Update. Suites: modules 641 tests OK,
  starter 305 tests OK (working tree includes untracked somatic
  work not in this commit).

## 1.172.0
- Credibility row-adapter shape integrity (docs/170):
  thought_from_row str()-manufactured phantom ids ("None",
  "True", "['a']") and defaulted a missing id to one shared
  thought; label rows leaked TypeError/KeyError; psych float()
  accepted ts "5"/True; memory str/float/bool coercions accepted
  tier None/123, "5"/True times, pinned="false" as pinned, and
  access_count -5/NaN as 0. All four adapters now refuse malformed
  shapes with ValueError; SQLite int id still coerces to text and
  normal shapes are unchanged. Claude commanded in 2 rounds;
  round-1 int-preservation/pinned-coercion failed execution
  verification, round-2 scope and rules adopted with invented
  field details not executed; the verified subset was implemented.
  Degrees held soul 81 / vessel 90 / proof 31; detached gate
  hardening, Update. Suites: modules 640 tests OK, starter 305
  tests OK (working tree includes untracked somatic work not in
  this commit).

## 1.171.0
- Credibility overflow and evidence-shape integrity (docs/169):
  Beta(1e308, 1e308) read trust 0.0 and contradictory
  1e308-weight outcomes read score 1.0 established via a nan
  term; dict/str evidence raised AttributeError; superseded_by
  123/ZWSP applied the cap and derived_from=[123, None] passed.
  Trust, trust_at and outcome aggregation now compute by stable
  scaling, record paths refuse atomically before storing inf,
  evidence lists validate at construction and consumption, and
  identity fields share the docs/168 visible canon. Claude
  commanded in 2 rounds; round-1 re-added existing guards and
  missed the outcome overflow and skill-sync, round-2 invented
  types/signatures and refused the legitimate empty default;
  the verified subset was implemented. Degrees held soul 81 /
  vessel 90 / proof 31; detached gate hardening, Update.
  Suites: modules 639 tests OK, starter 305 tests OK (working
  tree includes untracked somatic work not in this commit).

## 1.170.0
- Credibility canonical identity (docs/168): label_state split
  Yes / "yes " / YES from three independent sources into contested
  support, a registered "Wire" (official) was missed by
  source_id="wire" (unknown prior 0.5, not 0.8), duplicate canonical
  source/item ids both registered, ZWSP-only source/item/label
  passed, and a reversibility dict without "score" lowered the
  high-stakes threshold and routed proxy. Identity is now the
  docs/131 canon at registry keys, lookups and label aggregation
  (display ids preserved), invisible identities refuse, and
  score-less reversibility refuses. Claude commanded in 2 rounds;
  round-1 spec named nonexistent classes/paths and a third canon
  form, round-2 falsifiers and scope rationale partly failed
  execution verification; the verified subset was implemented.
  Degrees held soul 81 / vessel 90 / proof 31; detached gate
  hardening, Update.

## 1.169.0
- Human-gold provenance/content binding (docs/167): export_rows
  stripped evidence_kind="proxy" / human_gold=False into clean
  gold, score/agreement accepted proxy-flagged gold at 1.0, and
  id alone bound content (different lines both sides still read
  precision/agreement 1.0); blind/export accepted None, non-text
  and ZWSP-only lines, ZWSP-only ids passed. Gold entry points now
  refuse non-human provenance (canonical identity, human_gold
  exactly True), bind content canonically where both lines are
  present (lineless shape unchanged), and require visible lines.
  Claude commanded in 2 rounds; round-1 preserve-flags design
  failed execution verification, round-2 refusal implemented
  against the actual API. Degrees held soul 81 / vessel 90 /
  proof 31; detached gate hardening, Update.

## 1.168.0
- Inventory visible-commitment integrity (docs/166): proof hole,
  measurement and falsifier of only ZWSP/BOM accounted a cycle
  and a ZWSP-only result closed its audit; measurement=123 /
  falsifier=True were str()-coerced into commitments, why_owner
  ZWSP passed owner-time pricing, history_backtest iterated
  dict keys as subjects, and 1e308+1e308 owner minutes totalled
  inf. Commitment text now needs visible text (_canon predicate,
  stored text unmutated, ZWNJ in visible text preserved),
  mappings are not batches, non-finite totals are unmeasured.
  Claude consulted 1 round; its spec failed execution
  verification against existing contracts and was not executed
  as written. Degrees held soul 81 / vessel 90 / proof 31;
  detached gate hardening, Update.

## 1.167.0
- User-model-store residual integrity (docs/165): the three
  docs/164 residuals close. why_patterns min_support 0/-1/True
  returned a single-trace why as a "pattern" and NaN silently
  returned [], now a non-bool int >= 2 like associations.
  generate_candidates limit 0/-1/NaN silently generated nothing
  and "5"/None crashed mid-cycle, now a non-bool int >= 1.
  calibrate bins=10**6 built 1,000,000 bin dicts (3.13s, one
  pair), now capped at 1000; pairs shape errors raise ValueError
  uniformly, generator pairs preserved. Dict-as-pairs and sparse
  bin output recorded residuals. Claude commanded in 3 rounds,
  Muse probed/verified/implemented; round-1 spec assumed
  3-tuple pairs and pytest, corrected by execution. Degrees
  held soul 81 / vessel 90 / proof 31; Update.

## 1.166.0
- User-model-store integrity (docs/164): owner row arriving as
  source="Owner" was stored uncanonicalized and system-overwritten
  (SQL guard compares exact 'owner'; parent canonicalizes since
  docs/161), now=NaN/-inf stated immortal confidence in
  state/effective/associations, support="99" coerced and
  auto_activate_support=-1 activated every proposal, whys="abc"
  stored per-character tokens, associations(window="bogus")
  returned [] and limit=-1/0/True mis-sliced, respelled
  self-merge/self-link and link cycles accepted. Store now
  follows parent contracts: _canon source, string note/rationale,
  finite now guard, non-bool int counts, window/limit validation,
  canonical self-reference and cycle refusal, ingest shape
  ValueError with tuple/generator preserved. why_patterns
  min_support, generate limit and calibrate bins bound undecided.
  Claude commanded in 3 rounds, Muse probed/verified/implemented.
  Degrees held soul 81 / vessel 90 / proof 31; Update.

## 1.165.0
- Proxy-label canonical identity (docs/163): claim_allowed allowed
  proxy evidence for human__gold, human.gold, human<ZWSP>gold,
  fullwidth and human/gold respellings; invisible-only labeler
  accepted; score_proxy matched id True to id 1. Separator
  canonicalization (NFKC, format/control as separators, non-alnum
  runs to one underscore), visible-name labeler check, bool-id
  refusal in score_proxy. Concatenation/homoglyphs/synonyms and
  evidence provenance undecided. Claude commanded in 3 rounds,
  Muse probed/verified/implemented. Degrees held soul 81 /
  vessel 90 / proof 31; Update.

## 1.164.0
- Thought-ledger canonical identity (docs/162): outcome replay
  dedupe was exact detail match, so case/whitespace/format
  respellings of one evidence moved weight 0.3 -> 0.8; label
  one-source-one-vote was strip+casefold, so 4 respellings from
  one source became 4 votes; invisible-only thought text was
  accepted. Dual canonical forms (labels are identifiers, spacing
  removed; details are prose, spacing collapsed; hyphens
  preserved), legacy rows canonical-compared, empty detail stays
  valid. Claude commanded in 3 rounds, Muse probed/implemented.
  Degrees held soul 81 / vessel 90 / proof 31; Update.

## 1.163.0
- User-model identity integrity (docs/161): sensitive refusal
  evaded 5/5 by spelling (mental-health, health_status,
  user_health, political opinions, religious-belief),
  source="owner " demoted the owner record so system inference
  overwrote it, invisible/NaN values stated, threshold=0 stated
  confidence-0.01 records, duplicate traces manufactured pattern
  support 2, unknown graph window read as no associations.
  Separator-canonical segment refusal, canonical source, value
  and threshold validation. Degrees held soul 81 / vessel 90 /
  proof 31; Update.

## 1.162.0
- Extractor invisible-blank integrity (docs/160): a gold line of
  only format characters (ZWSP/BOM/word-joiner) passed the blank
  check and scored a guaranteed gold-none point at precision/
  recall 1.0; None read as a measured "none", non-text crashed,
  format-only brain_id/gold id named nothing visible. Visible-
  blankness via one Cf helper, non-text raises, cue matching and
  Cf-in-visible-text untouched. Degrees held soul 81 / vessel 90 /
  proof 31; Update.

## 1.161.0
- Neural score/holdout integrity (docs/159): empty metrics scored
  perfect, NaN/inf/out-of-range predictions clamped to perfect,
  y=2 gave negative log-loss, single-class AUC read 0.5, the
  holdout vault never checked its fingerprint (tampered labels
  scored ~0, force="no" peeked, counters resettable), and NaN
  asserted confidence predicted ~1.0. Finite/unit guards, freeze
  verification, read-only counters. Degrees held soul 81 /
  vessel 90 / proof 31; Update.

## 1.160.0
- Vessel-hardening integrity (docs/158): string allowlist passed
  unlisted programs by substring, NaN escrow expiry never expired,
  k=True Shamir shares were plaintext, identity public key forged
  Ed25519 signatures, trusted="" skipped the trust check, and
  CostMeter counted outcome="no" with negative tokens/NaN seconds.
  Construction/record validation, holder-bound shares, canonical
  small-order-rejecting point decoding, byte-compared trusted key.
  Degrees held soul 81 / vessel 90 / proof 31; Update.

## 1.159.0
- Human-dimensions registry integrity (docs/157): "JA"/fullwidth/
  zero-width language spellings switched classify_kind off and read
  ("none", 0.4); blank/None text and unknown language read the same
  measured none; gap_candidates iterated a bare string per
  character; LANGS/DIMENSIONS/KIND_MARKERS were rewritable
  in-process. Canonical identity, unmeasured raises, registries
  recursively frozen. VERSION/CHANGELOG reconciled: entries
  1.147.0-1.158.0 below reconstructed from commit subjects/docs
  (file still read 1.146.0 while commits claimed v1.158.0).
  Degrees held soul 81 / vessel 90 / proof 31; Update.

## 1.158.0
- Professional numeric integrity (docs/156).

## 1.157.0
- Registry/lifecycle/scheduler integrity (docs/155).

## 1.156.0
- Scale capacity integrity (docs/154).

## 1.155.0
- Credibility temporal integrity (docs/153).

## 1.154.0
- Human-likeness guard integrity (docs/152).

## 1.153.0
- Long-horizon governance integrity (docs/151).

## 1.152.0
- Opinion-gate integrity (docs/150).

## 1.151.0
- Pseudo-embodiment gate integrity (docs/149).

## 1.150.0
- Consent gate integrity (docs/148).

## 1.149.0
- Calibration gap integrity (docs/147).

## 1.148.0
- User model scale / neural real-data training + calibration
  (docs/145, docs/146; both commits claimed v1.148.0).

## 1.147.0
- User model confidence/time-context/graph (docs/144).

## 1.146.0
- Psych gate integrity (docs/143): check_intervention allowed
  "Guilt" / fullwidth guilt / "urgency pressure" / None;
  fullwidth/zero-width "delete" and 送信してください routed
  proxy under measured fatigue; urgent="no" switched the
  fatigue gate off; confidence NaN/5, whitespace signal and
  far-future ts were stored, ts NaN crashed current_state;
  FORBIDDEN_VARIABLES was mutable; a stale owner correction
  blocked fresh fatigue forever. Both copies: canonical
  identity/text, finite unit guards, read-only registries,
  only urgent=True is urgent, selection by decayed
  confidence then owner rank. Degrees held soul 81 / vessel
  90 / proof 31; Update, not Evolution.

## 1.145.0
- Holdout leakage integrity (docs/142): validate_split("h1",
  ["h1"]) read disjoint (bare string per character), zero-width/
  fullwidth/decomposed id spellings evaded overlap, a zero-width
  claim key bought a second registration, {"f1": nan} confirmed,
  and reg.claims mutation reset the one confirmation. Both
  copies (modules + starter crucible): collection-of-str/int ids,
  NFKC+format-strip identity, non-finite result refused without
  consuming, registry state private with copy returns. Degrees
  held soul 81 / vessel 90 / proof 31; Update, not Evolution.

## 1.144.0
- Mind-rebuild gate integrity (docs/141): whitespace claim/
  evidence/counterargument/owner value, bool credibility and
  NaN/negative/bool cost-risk-time were conclusion-eligible
  at cap 0.31; string credibility crashed; mutable CORPUS /
  LAYER_SOURCES aliases rewrote later readings; degrees()
  re-minted stale vessel 92 / external 71 / set 64. Blank and
  malformed now read missing (never crash), registries are
  read-only with copy returns, degrees vessel 90 / external
  "20-40". Degrees held soul 81 / vessel 90 / proof 31;
  Update, not Evolution.

## 1.143.0
- Language-tripwire integrity (docs/140): lang="JA"/fullwidth/
  zero-width spellings and target="Business" switched negation
  and register checks off (clean/no-negation); unknown lang
  read clean, blank text claimed ("en", 0.3), mutable
  NEGATION/TUNISIAN_MARKERS could be cleared, "whenever"
  matched "never". Identity and text now canonicalize
  NFKC+format-strip+casefold, blank is unmeasured ("und"),
  unknown language takes safest verdict, registries read-only,
  Latin cues need letter boundaries. Degrees held soul 81 /
  vessel 90 / proof 31; Update, not Evolution.

## 1.142.0
- Dimension-frame proof-cap integrity (docs/139): writing a
  DimensionReading(5.0, 5.0) directly into readings minted
  proof_cap 25.0 and allowed claim strength 20; whitespace
  evidence, bool/string values, felt=True, mutable DIM_IDS/
  COUPLINGS and NaN-uncertainty activation all passed.
  coordinate() now revalidates every reading, one finite
  non-bool unit guard covers values/credibility/strength,
  registries are read-only. Degrees held soul 81 / vessel 90 /
  proof 31; Update, not Evolution.

## 1.141.0
- Thinking-harness gate integrity (docs/138): whitespace-only
  evidence/counterargument was conclusion-eligible, cost_risk_time
  "no"/NaN/negative passed the full transition gate, NaN
  credibility suppressed the lateral jump, new_evidence="no"
  kept empty spin running, invented coverage reported 20/7 and
  gate_passed="no" counted 20/20. Gates now canonicalize
  identity, refuse blank fields, validate finite measurements,
  count only named frame values. Degrees held soul 81 /
  vessel 90 / proof 31; Update, not Evolution.

## 1.140.0
- Premise-gate snapshot integrity (docs/137): an empty gate
  passed everything; severity was read live while patterns
  were cached, so mutating a Premise after gate construction
  downgraded reject to flag and assert_passes let it through;
  fullwidth/zero-width duplicate keys were accepted;
  check(None/[]/{}) read pass. Gate now snapshots premises at
  construction, empty/non-Premise lists raise, keys
  canonicalize like matching, non-text check raises. Degrees
  held soul 81 / vessel 90 / proof 31; Update, not Evolution.

## 1.139.0
- Inventory malformed-row integrity (docs/136): non-dict ledger
  rows crashed ledger_summary, losing all accounting;
  cycle_governor crashed on missing history, history_backtest
  on non-string subjects, closure_audit on non-record
  proposal/outcome. Malformed now counts detached/unmeasured,
  never crashes, normal shapes unchanged. Degrees held
  soul 81 / vessel 90 / proof 31; Update, not Evolution.

## 1.138.0
- Observer registry integrity (docs/135): the mutable OBSERVERS
  registry let self-observation flip to independent (coverage
  0.0 -> 1.0) or a fake independent observer be added;
  coverage crashed on bare-string/non-dict items, silently
  dropped unknown observer names, and read bare-string
  observers per character; disappeared_with_regime="no" read
  surface; observe allowed blank target, untimed claim, bool
  value. Registry and PREMISE_FATES are now read-only, shapes
  raise or read undecided, normal shapes unchanged. Degrees
  held soul 81 / vessel 90 / proof 31; Update, not Evolution.

## 1.137.0
- Auth-gate integrity (docs/134): window=-1 or NaN silently
  disabled the bearer rate limit (15 wrong attempts, then the
  correct token accepted); now=NaN/inf cleared an engaged
  lockout; session_ttl=inf/NaN crashed issue_session at first
  use; non-string token/header crashed. Config now validated
  at construction (finite window/ttl > 0, max_failures int
  >= 1, string token), degenerate now/header never
  authenticate. Degrees held soul 81 / vessel 90 / proof 31;
  Update, not Evolution.

## 1.136.0
- Soul-evolution proxy integrity (docs/133): compliance_proxy
  returned 1.1 for negative corrections, -1.0 for corrections
  above events, NaN for NaN corrections, and 1.0 perfect
  compliance for events=inf; events=0 crashed; the mutable
  REGISTER global let any caller rewrite recorded corrections
  to 0; owner_link_proxy echoed negative/NaN counts;
  gate_pass_rate crashed on bare-string/non-dict claims and
  double-counted duplicate claims. Now counts are non-bool
  ints with corrections<=events, zero events is unmeasured,
  REGISTER is read-only, duplicates refused. Degree 81 and
  proof 31 held; Update, not Evolution.

## 1.135.0
- Proof-actions integrity (docs/132): calibration_error returned
  0.0, perfect calibration, for NaN probabilities, p above 1, and
  bins <= 0, because degenerate pairs fell in no bucket;
  wilson(NaN, n) returned (0, 1) and negative n an inverted
  interval; eligibility accepted horizon_passed="no", a blank due
  date, and respelled circular basis; field_trace yields exceeded
  1; proof_degree reported 500 and -70. Now finite non-bool
  guards with range checks, canonical basis identity, duplicate
  and mutated frozen suites refused. Proof 31 held; Update, not
  Evolution.

## 1.134.0
- Inventory identity integrity (docs/131): zero-width and
  fullwidth respellings evaded same-family/owner checks in
  modules/inventory.py and counted as inventory; NaN/inf owner
  minutes summed as measured; bare-string queue crashed, blank
  why_owner passed; respelled proof hole evaded the governor's
  unclosed-hole block. Now one canonical identity (NFKC +
  format-char strip + casefold) and finite non-bool minute
  guards. Proof 31 held; Update, not Evolution.

## 1.133.0
- Vessel friction score integrity (docs/130): speedup NaN/inf
  scored 88, above the normal measured 86 (min(100, NaN) keeps
  100), so a failed measurement raised the vessel score;
  benchmark/cost NaN, negative, and bool shapes also scored;
  _wave inflight=0 deadlocked, n=-3 reported negative
  throughput, latency=-1 inflated throughput, rate_limit=NaN
  silently disabled the simulated limit. Now finite non-bool
  guards on every numeric entry point. Proof 31 held; Update,
  not Evolution.

## 1.132.0
- Parallel50 budget/dedupe integrity (docs/129): NaN cap/charge
  disabled the hard budget cap (later $999 charge passed),
  needs_api="no" charged the paid route, a duplicate of a failing
  task read deduped success with result None, cached None re-ran,
  batch size=-1 dropped every item, max_inflight=0 deadlocked,
  BudgetExceeded crashed the whole run. Now finite non-bool
  guards, one flag definition, sentinel cache, whole-outcome
  dedupe, per-task budget errors. Proof 31 held; Update, not
  Evolution.

## 1.131.0
- KPI baseline integrity (docs/128): kpi_report marked NaN/"high"/
  True/-3 values "measured" and silently dropped typo'd KPI names;
  rate returned NaN/-0.5/1.5; funnel NaN stage became bottleneck
  with no violation; accumulation [1, NaN, 0] read monotonic;
  ablation_plan("cost") planned per character. Now finite non-bool
  guards, rate KPIs in [0,1], unknown names raise. Proof 31 held;
  Update, not Evolution.

## 1.130.0
- Acceleration claim integrity (docs/127): evolution_cycle
  claimed evolution for evidence="no", holes True/1.5, minutes
  NaN/inf/-5/True, and fastest_cycle crowned the NaN cycle;
  trained gate promoted on baseline=-inf and n=200.5; NaN/inf
  evidence won competition; " Claude "/"claude" counted as two
  independent judge families; parallel_plan max_workers=0 looped
  forever. Now finite non-bool guards, one flag definition
  (True/1, False/0/None; strings never), canonical judge family,
  unique ids. Degrees held soul 81 / vessel 90 / proof 31.
  Update, not Evolution.

## 1.129.0
- Evolution-kernel non-adopt integrity (docs/126): adopt() was
  hardened (docs/112) but pick_judge/answer_gate compared raw
  family strings, so " Claude " judged/critiqued claude as
  independent; benchmark inf claimed improved and vanished
  metrics were dropped; snapshot aliased live state and
  rollback restored forged hashes; future ts amplified memory
  weight, predicted="no" counted FP, owner_approved="no" read
  approved, stale cap NaN/base=2.0 claimed. Now one canonical
  family identity, unmeasured benchmark rows, hash-verified
  deep-copy rollback, finite non-bool guards. Suite: 492 tests
  pass (includes one untracked other-workstream test file, not
  committed). Degrees held soul 81 / vessel 90 / proof 31.
  Update, not Evolution.

## 1.128.0
- Human-gold score/export integrity (docs/125): one gold row
  duplicated 100x claimed n_gold=100, precision/recall 1.0;
  duplicate queue ids flipped the scored prediction last-wins;
  invalid gold/predicted labels became silent fp/fn; export
  laundered kind "bogus" and duplicates into clean gold; a
  gold id missing from the queue fabricated recall 0.0; True
  collided with id 1; mixed str/int ids crashed agreement.
  Now typed id identity and duplicate/label/join refusals in
  blind/agreement/score/export/label-resume. Degrees held
  soul 81 / vessel 90 / proof 31. Update, not Evolution.

## 1.127.0
- Proof sprint/micro integrity (docs/124): proxy evidence raised
  human components under respelled names ("Human_Gold",
  "human-gold", 5/5); NaN cap/spend inverted the $50 hard cap,
  negative spend made headroom; a None job result counted as
  evidence and claimed a degree; blank hole, bool budget and
  inflight 10000 accepted; NaN score crashed instead of
  recording failure. Now canonical identity, finite non-bool
  guards, None is not evidence, invalid score is a recorded
  gate failure. Degrees held soul 81 / vessel 90 / proof 31.
  Update, not Evolution.

## 1.126.0
- Hierarchy gate integrity (docs/123): depth/budget/spent NaN and
  negative depth delegated freely; respelled or empty judge family
  verified as independent; NaN handoff budget validated; invalid
  arbitration shapes could win. Now finite non-bool guards,
  canonical family identity, invalid shapes unmeasured/denied in
  both hierarchy copies. VERSION lag (1.124.0 vs 1.125.0) fixed.
  Skill-sync last-50 measured 44/44 accounted, waived 0. Degrees
  held soul 81 / vessel 90 / proof 31. Update, not Evolution.

## 1.125.0
- Cost/budget integrity (docs/122): NaN estimate, NaN cap and a NaN
  recorded actual each inverted BudgetBook hard caps to allowed;
  NaN burn read "normal"; verified="no" accepted; respelled judge
  family evaded independence; NaN cache TTL was immortal. Now
  finite non-bool guards at every cost entry point, exact-bool
  flags, canonical judge-family identity. Real spend/price accuracy
  unmeasured. Degrees held soul 81 / vessel 90 / proof 31. Update,
  not Evolution.

## 1.124.0
- Decision-safety integrity (docs/121): zero-width/fullwidth
  respellings of hard-stop verbs passed both gate copies and routed
  to proxy; negative declared amount scored safest; authority_check
  allowed NaN amount/cap, bare-string and respelled categories,
  bool amount, and crashed on list hard_gates; " impossible "
  rollback crashed. Now scan/amount extraction normalize NFKC and
  strip format chars, invalid measurements are unmeasured (deny /
  owner / component max, named), category identity canonicalizes.
  Paraphrase evasion undecided. Degrees held soul 81 / vessel 90 /
  proof 31. Update, not Evolution.

## 1.123.0
- Chain owner-boundary integrity (docs/120): owner kinds respelled
  six ways ("external sending", "external-sending", zero-width,
  fullwidth, "people/contract") auto-ran instead of owner_decision;
  bool numerics, blank names and bare-string depends_on were
  accepted, canonical duplicates coexisted, mutated steps were
  never revalidated. Now kind/name identity is canonical (NFKC,
  format chars removed, casefold, separators folded), invalid
  shapes raise, schedule() revalidates and resolves dependencies
  canonically. Synonym kinds undecided. Degrees held soul 81 /
  vessel 90 / proof 31. Update, not Evolution.

## 1.122.0
- Intervention measurement integrity (docs/119): truthiness inverted
  the claim gates, measured: classify_evolution with every flag the
  string "no" returned Self-Evolution, occurred="no" counted
  unnecessary at rate 1.0, autonomy rates 1.0 from "no" with
  value NaN/inf, task measurement accepted success="no", duplicate/
  blank ids, NaN duration and inf cost at success_rate 1.0, and
  ablation deletion returned delete=True on all-NaN inputs. Now only
  exact bools count, invalid is unclassified/unmeasured/demoted,
  invalid task rows raise, and deletion blocks on unmeasured inputs.
  Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution.

## 1.121.0
- Proof-remaining one definition (docs/118): proof_remaining carried
  a second, looser claim_allowed than proxy_labels (docs/113),
  measured: "Human-Labels" and "human_gold" with proxy evidence
  allowed, n=NaN/True/0.5/inf counted as evidence; calibration
  p=2,y=2 scored perfect Brier 0.0 in no bin, p=NaN poisoned the
  aggregate; link_hit_rate(-5,10)=-1.0, queue completeness -1.0/1.5,
  happiness_proxy(-3)=-3. Now claim_allowed is the one proxy_labels
  definition re-exported (identity-tested), invalid calibration
  pairs raise, invalid counts are unmeasured (None). Alias metric
  names undecided. Degrees held soul 81 / vessel 90 / proof 31.
  Update, not Evolution.

## 1.120.0
- Thought ledger integrity (docs/117): the labeled-thought ledger
  manufactured evidence from invalid shapes, measured:
  confidence=NaN stored weight NULL and poisoned stats, inf/2/-1
  gave weights inf/1.2/-0.6; outcome replay x5 moved weight
  0.3 to 0.8; orphan labels, respelled labels as separate votes,
  label confidence=inf, blank text/label all accepted; tampering
  confidence/weight/synthetic still verified ok; source="Human"
  bypassed the owner gate. Now confidence finite in [0,1],
  source/type/label/outcome canonicalize, identical outcome
  replay is a no-op, chain binds confidence+synthetic (legacy
  rows verify under the old formula). Detail-respelling and
  unchained label rows undecided. Degrees held soul 81 /
  vessel 90 / proof 31. Update, not Evolution.

## 1.119.0
- Premise gate integrity (docs/116): the standalone premise
  tripwire downgraded its strongest verdict on a typo, measured:
  severity "Reject"/"REJECT"/" reject "/"block"/""/None/True all
  returned "flag" on a hit and assert_passes did not raise;
  blank phrases rejected every text, non-string phrases crashed
  at check time, a bare string phrase matched per character;
  "wire\tthe\nmoney", NBSP, zero-width and fullwidth spellings
  passed. Now severity canonicalizes and unknown fails closed to
  "reject", malformed config raises at construction, matching
  normalizes NFKC/format chars with phrase whitespace as \s+.
  Paraphrase still evades, undecided. Degrees held soul 81 /
  vessel 90 / proof 31. Update, not Evolution.

## 1.118.0
- Opinion gate integrity (docs/115): the gates scoping autonomy
  inverted on unmeasured input, measured: autonomy_scope(NaN,
  reversible)="autonomous" and (NaN, irreversible)=
  "owner-confirm" instead of "owner"; inf/1.5/True competence
  and reversible="no" also autonomous; " Role "/"ROLE" evaded
  the proliferation freeze; whitespace fields closed a proof
  hole, calibrated a degree and ran a cycle; degree value
  NaN/"high" claimed calibrated; training minimum=0 let zero
  human-validated examples train; link_hit_rate(-5,10)=-1.0
  and (10,-5)=2.0 identifiable. Now invalid shapes take each
  gate's safest verdict (owner/frozen/demoted/blocked/park/
  unidentifiable), kind identity canonicalizes. Alias kinds
  still evade, undecided. Degrees held soul 81 / vessel 90 /
  proof 31. Update, not Evolution.

## 1.117.0
- Credibility integrity (docs/114): the central credibility score
  turned a failed measurement into the maximum claim, measured:
  _clamp(NaN)=1.0, so band(NaN)="established", decision_gate(NaN)
  routed proxy at credibility 1.0 (tighten-only inverted),
  cost tier cheapest, prediction unshrunk; alpha=inf trust NaN
  clamped to max; "Wire"/"wire "/"WIRE" counted as 3 independent
  corroborations and the origin corroborated itself respelled.
  Now non-finite/bool/non-numeric refuse at the clamp and
  constructors, kind/independence identity canonicalize.
  Alias keys still evade, undecided. Degrees held soul 81 /
  vessel 90 / proof 31. Update, not Evolution.

## 1.116.0
- Proxy label integrity (docs/113): the guard keeping owner-proxy
  labels from raising human metrics was spelling-keyed, measured:
  "Human_Gold", " human_gold " and "human-gold" with proxy evidence
  all allowed; n=NaN/inf/True/0.5 all counted as evidence; the same
  proxy row counted five times (n=5, tp=5); invalid kinds scored
  instead of refused; duplicate ids last-won; blank id/labeler
  accepted. Now metric/evidence canonicalize, n must be a positive
  non-bool int, identical duplicates count once, conflicts raise.
  Caller-asserted human_gold provenance still believed, undecided.
  Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution.

## 1.115.0
- Adoption gate integrity (docs/112): the Evolution adoption gate
  adopted on invalid shapes, measured 10/10: NaN before/after (a
  failed measurement fell through both comparisons into
  "improvement"), inf, bool and string scores, "Claude " vs
  "claude" and unnamed author counted independent,
  unknown_tasks="no" truthy, cost_delta=-inf made equal scores
  "cheaper". Now adopt requires finite non-bool scores/deltas,
  canonical non-empty differing families, unknown_tasks exactly
  True; invalid is reject (unmeasured), never adopt or rollback.
  Alias families still evade, undecided. No unknown-task score was
  run; degrees held soul 81 / vessel 90 / proof 31. Update, not
  Evolution.

## 1.114.0
- Holdout confirmation integrity (docs/111): invalid shapes became
  discoveries/confirmations in both implementations
  (modules/holdout_discipline.py and starter/chief/crucible.py),
  measured: negative p-value and alpha/q > 1 rejected, BH kept
  everything on a NaN p-value, bool False counted as p=0, empty
  holdout validated ok/disjoint, " h1 " and 1-vs-"1" slipped split
  identity the frozen hash already merges, an empty key/holdout/
  result confirmed, respelling a confirmed claim key (" claim ",
  "CLAIM") confirmed again at a better score, and mutating the
  result dict rewrote the stored result. Now probabilities are
  finite and in range (bool refused), holdouts are non-empty sets
  of non-blank ids, claim keys canonicalize strip+casefold, empty
  results are refused without consuming the one confirmation, and
  the stored result is deep-copied. Holdout ids keep case (machine
  ids); alias keys still evade, undecided. No unknown-task score
  was run; degrees held soul 81 / vessel 90 / proof 31. Update,
  not Evolution.

## 1.113.0
- Observer numeric integrity (docs/110): invalid numbers became
  claims, measured: whitespace-only evidence and NaN/inf values
  returned claim_allowed, a NaN effect estimate reported
  "estimated", bool timestamps produced a lag, governor returned
  "continue" for NaN cost, NaN/inf decision value and negative
  cost (NaN compares False against every bound), and
  classify_layer called 5/3 regimes "instinct-near". Now observe
  refuses non-finite values/effect/timestamps and blank evidence,
  governor returns measure_first on invalid cost/value/cycles,
  and invalid regime counts are undecided/unmeasured. Observer
  field effect stays unmeasured; degrees held soul 81 / vessel
  90 / proof 31. Update, not Evolution.

## 1.112.0
- Inventory identity integrity (docs/109): classify_application
  counted eight degenerate shapes as inventory, measured: missing
  author/judgment, same-family and owner and circular-verifier
  evasion by case/whitespace, origin situation replayed with
  padding; ledger counted a duplicated row as 2 units and summed
  negative owner minutes. Identity is now canonical
  (strip+casefold), judgment/author required, verifier cannot be
  owner, duplicate units deduped, invalid minutes unmeasured.
  Inventory itself stays approximately zero/unmeasured, unit
  constructed pending owner confirmation; degrees held soul 81 /
  vessel 90 / proof 31. Update, not Evolution.

## 1.111.0
- Judge-agreement integrity (docs/108): human_gold.agreement claimed
  kappa 1.0 on four degenerate shapes, measured: duplicate ids
  (last-wins overwrite), labels outside KINDS (chance term spans
  KINDS only), single-class shared set (pe == 1 reported as perfect
  instead of undefined), and a 1-of-100 cherry-picked overlap with
  no coverage counts. Now duplicates and invalid labels are refused,
  pe == 1 reports kappa None, and a_only/b_only coverage is always
  returned. Different parent hole from the extractor run capped in
  docs/107; judge agreement (56.0%, kappa 0.21, docs/98) stays
  undecided, degrees held soul 81 / vessel 90 / proof 31. Update,
  not Evolution.

## 1.110.0
- Parent sub-hole cap (docs/107): seven extractor sub-hole cycles
  (docs/100-106) each closed its sub-hole while the parent, real
  recall on new frozen human gold, stayed unmeasured; exact-string
  repeat blocking (docs/97) allowed 7/7. cycle_governor now caps
  sub-holes per declared parent at 3 prior audits without recorded
  parent closure; closes_parent or a different hole still allows.
  Replay after: 3 allow, 4 block. Threshold constructed; parent
  omission evasion undecided. Backtest 141 commits: detached lower
  bound 11.3%, accounted upper bound 31.2%, inventory 0, soul 81 /
  vessel 90 / proof 31 held. Update, not Evolution.

## 1.109.0
- Extractor invisible-format duplicate (docs/106): the docs/105
  competition idea, run. Measured: same risk line plus ZWSP, word
  joiner or BOM (end/mid-word/before-cue) scored n=2, exact 2/2 in
  9/9 shapes; the earlier zero-width case deflated only because the
  cue broke. score_frozen duplicate comparison strips
  U+200B/U+2060/U+FEFF. ZWNJ/ZWJ/soft hyphen inflated identically
  but stay undecided (script/emoji/break semantics). 15 module
  tests pass, synthetic set unchanged. Real recall still unmeasured
  pending new frozen human gold (owner labeling). Inventory 0,
  soul 81 / vessel 90 / proof 31 held. Update, not Evolution.

## 1.108.0
- Extractor canonical duplicate (docs/105): the docs/104 competition
  idea, run. Measured: one risk line in NFC plus the same line in
  NFD under distinct ids scored n=2, exact 2/2, precision/recall
  1.0; one observation counted twice in different bytes.
  score_frozen duplicate comparison now NFC-normalizes first.
  NFKC compatibility folding and zero-width insertions stay
  undecided (may carry meaning; measured zero-width variant
  deflated recall to 0.5, a different shape). 14 module tests
  pass, synthetic set unchanged. Real recall still unmeasured
  pending new frozen human gold (owner labeling). Inventory 0,
  soul 81 / vessel 90 / proof 31 held. Update, not Evolution.

## 1.107.0
- Extractor blank gold line (docs/104): docs/102 refused duplicate
  and all-none gold, but a single blank row passed. Measured: one
  blank gold-none row plus one risk row scored n=2, exact 2/2,
  precision/recall 1.0; the blank point is guaranteed by
  construction (fallback abstains on empty input), so it inflates
  n while measuring nothing. score_frozen now refuses empty or
  whitespace-only gold lines whatever the label; 6/6 shapes
  refused, 13 module tests pass, synthetic set unchanged.
  Punctuation-only lines undecided, not refused. Real recall still
  unmeasured pending new frozen human gold (owner labeling).
  Inventory 0, soul 81 / vessel 90 / proof 31 held. Update, not
  Evolution.

## 1.106.0
- Extractor per-class recall (docs/103): the docs/102 competition
  idea, run. Measured: 9/9 risk correct plus 1/1 decision missed
  scored aggregate recall 0.9 with nothing showing decision was
  0/1; class counts give denominators, not correct counts. Every
  score now carries per_class_recall for all KINDS as {gold,
  correct, recall}, absent class recall None (unmeasured, never 0
  or 1); no macro average, no per-class floor before human gold.
  Synthetic set (28 rows) aggregate unchanged, per-class 1.0 at
  gold=4 each; 12 module tests pass. Real recall still unmeasured
  pending new frozen human gold (owner labeling). Inventory 0,
  soul 81 / vessel 90 / proof 31 held. Update, not Evolution.

## 1.105.0
- Extractor gold-set integrity (docs/102): docs/100/101 left
  duplicate lines under distinct ids and class balance undecided.
  Measured: same line twice scored n=2 precision/recall 1.0 (one
  observation double-counted), conflicting gold on one line capped
  exact at 1/2 arbitrarily, whitespace variants inflated the same
  way, and all-none gold returned exact 2/2 with precision/recall
  None. score_frozen now refuses duplicate whitespace-normalized
  lines and all-none sets; every score carries gold_class_counts
  (zeros included) so a single-class 1.0 is not quoted as general
  recall. Balance disclosed, not enforced. Four shapes 4/4 refused;
  synthetic set (28 rows, 4/class, 0 duplicates) unchanged. Real
  recall still unmeasured pending new frozen human gold (owner
  labeling). Inventory 0, soul 81 / vessel 90 / proof 31 held.
  Update, not Evolution.

## 1.104.0
- Extractor attribution integrity (docs/101): docs/100 required a
  brain to be named; the reverse stayed open. Measured three
  shapes scoring precision/recall 1.0 under a brain name with zero
  brain predictions: brain_id with no brain (ghost attribution),
  a brain always raising, and a brain always returning an invalid
  label (fallbacks=n). extract now refuses a brain_id with no
  brain; score_frozen refuses a zero-prediction brain and every
  score carries brain_predictions, fallback_rate, and attribution
  (declarative / brain / brain+declarative_fallback). Three shapes
  3/3 refused; synthetic set unchanged; no other caller in repo.
  Real recall still unmeasured pending new frozen human gold
  (owner labeling). Inventory 0, soul 81 / vessel 90 / proof 31
  held. Update, not Evolution.

## 1.103.0
- Extractor harness integrity (docs/100): measured four degenerate
  shapes the docs/99 harness allowed: an unnamed brain scoring 1.0
  with brain_id None (unattributable under brain replaceability),
  duplicate gold ids inflating n 1 to 5 at precision 1.0, an
  invalid gold label scored silently, and an empty gold set
  returning a score-shaped n=0. extract now requires a non-empty
  brain_id with any brain; score_frozen refuses empty/non-list
  sets, malformed rows, duplicate ids, and gold outside KINDS
  before the hash check. Four shapes 4/4 refused after; synthetic
  set unchanged; no other caller in repo. Real recall still
  unmeasured pending new frozen human gold (owner labeling).
  Inventory 0, soul 81 / vessel 90 / proof 31 held. Update, not
  Evolution.

## 1.102.0
- Declarative extractor prototype, brain-replaceable (docs/99):
  deterministic EN/JA declarative fallback with explicit abstention
  plus a validated brain adapter (any callable; invalid label or
  exception falls back, source and brain_id recorded), addressing
  the 0/48 definition mismatch without binding the core to one
  hosted model. score_frozen refuses a gold set whose SHA-256
  differs from the frozen hash. Synthetic set 28 items scores
  28/28 as a harness check only (cues co-authored, circular);
  paraphrase without cues abstains, recorded as a limit. Real
  recall unmeasured until scored once on new frozen human gold.
  Inventory 0, soul 81 / vessel 90 / proof 31 held. Update, not
  Evolution.

## 1.101.0
- Parallel evidence intake and core migration direction (docs/98):
  framework pilot 480 executions / 960 judgments (full 60.0%, best
  comparator 52.5%, judge agreement 56.0% kappa 0.21, record-only
  20.7%, main-test n provisionally 288-348, spend $7.95); extractor
  0/48 root cause is definition mismatch (marker type vs declarative
  gold); safety blind v4 42/80 with danger miss 95% measured as
  gate-scope mismatch, scope undecided; unknown-task set of 20
  verified and refrozen; external capability scores 20 and 25 of
  100, soul/vessel degrees unsupported; synthetic-only GPU route
  measured (heldout 93.4% to 100.0%); four-family parallel judging
  960 in about 20 minutes, position degeneration measured and
  removed by split-and-reshuffle. Core migration direction recorded:
  OS code as core, replaceable model brains, small cloud server
  candidate, personal machine excluded, user cap 10. Inventory 0,
  soul 81 / vessel 90 / proof 31 held. Update, not Evolution.

## 1.100.0
- Post-cycle closure audit (docs/97): closure_audit checks a finished
  cycle against its pre-registered measurement/falsifier (closed /
  falsified / unclosed_unmeasured / not_auditable); cycle_governor
  blocks repeating an unclosed hole or a falsified identical
  commitment. Identical repeat measured allowed before, blocked
  after. Backtest 131 subjects: detached lower bound 12.2%,
  unclassified unmeasured. Same-family proxy, inventory 0, proof 31
  held. Update, not Evolution.

## 1.99.0
- Falsifiable proof hole (docs/96): a proof_hole claim now needs
  proof_measurement and proof_falsifier, and inventory_units must
  be a non-negative integer count. Loophole shapes measured 4/4
  allowed before, 4/4 blocked after; empty-spin exemption only
  for a falsifiable hole. Backtest 130 subjects: detached lower
  bound 12.3%, unclassified unmeasured. Same-family proxy,
  inventory 0, proof 31 held. Update, not Evolution.

## 1.98.0
- Pre-work cycle governor (docs/95): cycle_governor blocks a
  proposed cycle before work when it names no constant, neither
  an inventory unit nor a proof hole, a queue addition without
  why_owner, or follows two detached cycles without a named
  hole. Backtest bounds over 129 subjects: detached lower bound
  12.4% (last 30: 53.3%), unclassified unmeasured. Same-family
  proxy, inventory 0, proof 31 held. Update, not Evolution.

## 1.97.0
- Detached share backtest (docs/94): history_backtest bounds the
  detached share over all 128 commits (gate-hardening lower bound
  12.5%, last-30 53.3%; accounted upper bound 31.25%;
  unclassified unmeasured, never silently detached). Same-family
  keyword proxy, inventory 0, proof 31 held. Update, not Evolution.

## 1.96.0
- Contradiction classes (docs/93): owner-approved sorting of
  contradictions into A resolved by definition split (6),
  B structural (9, driver under governor), C undecided (5,
  owner decision waiting, not filled with claims), D divergence
  (4, close by proof). Nonverbal layer: observation requires a
  cut, observed form is translation not original, verbalization
  destroys, nonverbal cuts exist, delayed verbalization,
  record the cut and what fell, language bidirectional, silence
  as reception form. Soul 81 / vessel 90 / proof 31 held.
  Update, not Evolution.

## 1.95.0
- Integral inventory ledger (docs/92): modules/inventory.py
  measures accumulation instead of counting records. Inventory
  only on third-party, different-family, independently verified
  correct application outside origin situation with a named
  constant; no constant = detached, same-family/circular =
  record_only. cycle_accounting rejects queue additions without
  why_owner; unrecorded owner minutes are None, never zero.
  Backtest on own history: 126 commits, 0 recorded third-party
  applications, inventory 0 measured under the provisional
  (constructed, owner-confirmation-pending) unit. Soul 81 /
  vessel 90 / proof 31 held. Update, not Evolution.

## 1.94.0
- Observer core (docs/91): modules/observer.py consolidates
  scattered observer mechanisms (metacognition dialogue wrapped,
  supervisor, premise gate, owner, external AI, future self)
  into one registry/entry. Unobserved = unmeasured never zero;
  lag and observation effect explicit; coverage audit discounts
  same-family correlation; regime-persistence layer test with
  undecided allowed; vocabulary gaps; observer governor (cost
  vs decision change, 2 no-change cycles stop). soul_evolution
  import routed to consolidated path; nothing deleted (distinct
  failure modes). Premise fates in docs/91: more observers
  better fallen, layers real fallen, field effect undecided.
  Soul 81 / vessel 90 / proof 31 held. Update, not Evolution.

## 1.93.0
- Skill-sync fixture data (docs/90): XML/JSON under a
  fixtures/ segment is code. Fixture HTML (docs/86) and JS
  were gated but the 7 XML feed fixtures and 1 JSON fixture
  the snapshot tests assert against staged as no_code, so
  weakening a feed changed what tests prove silently.
  Segment-scoped, measured extensions only; csv/txt fixtures
  unmeasured, undecided. Backtest: 124 commits, zero
  reclassified, waiver creep 0%; >=90% not claimed until
  measured. Proof 31 held.

## 1.92.0
- Vision-definition problem statement (docs/89): owner problem
  statement 3 incorporated anonymized, cross-linked with docs/87
  and docs/88, 4 questions answered under premise attack. The
  0.001-to-1 scale falls as measurement (no denominator);
  completeness falls as yardstick; alternative adopted: decision
  improvement per definition unit, with placement. Six holes
  sorted: measurement-proxy design, partial refusal list and
  versioning closable now; happiness weights, strength, selfhood
  criterion and near waypoints wait on owner decision; final
  weights, far time axis and completeness structurally
  unclosable. Divergence evidence from recorded choices:
  detached accumulation vs stated inventory, version/test growth
  vs proof 31, constants not governing accumulation, owner time
  unpriced (queue 46, overdue 8), happiness/strength/selfhood
  binding no recorded decision. Versioning governor: versions
  scored by decisions changed, no-decision versions demoted to
  decoration, owner correction always wins. Proof 31 held.
  Update, not Evolution.

## 1.91.0
- Purpose-function problem statement (docs/88): owner problem
  statement 2 incorporated anonymized, cross-linked with docs/87,
  4 questions answered under premise attack. Objective hierarchy:
  owner happiness end, inventory/proof means, earning demoted to
  later phase, learning sub-means; means-promotion already
  measured (detached gate/media/synthetic cycles). First phase
  NOT ended: gated by proof 31, extractor 0/48, inventory
  approximately zero; phase-end criteria proposed as constructed
  definition, undecided pending owner confirmation, no date
  promised. Governor bounds cycle cost, not purpose; owner labor
  not governed (queue 46, overdue 8), owner hours to be priced as
  cost. Einstein/perfection demoted to bounded asymptote with
  staged proxies and stops. Proof 31 held. Update, not Evolution.

## 1.90.0
- Derivative-to-integral problem statement (docs/87): owner
  problem statement incorporated anonymized, 5 questions answered
  under premise attack. Integrand unit proposed as constructed
  definition, undecided pending owner confirmation; measured
  inventory approximately zero (proxy agreement 43.3%, extractor
  recall 0/48); detached accumulation named (gate cycles, media
  ingest, synthetic volume); translation unbuilt; credibility
  decay uncalibrated; stop/takeover/unknown-task tests
  pre-registered, none run. Proof 31 held and does not include
  accumulation measurement. Update, not Evolution.

## 1.89.0
- Skill-sync HTML (docs/86): .html outside a results/ segment
  is code; the web UI, demo site pages and test-fixture pages
  are shipped surface and proof input, so weakening them must
  sync skills or carry a visible waiver, while results output
  HTML stays no_code. Backtest all 120 commits: zero
  reclassified, waiver creep 0%. Proof 31 held.

## 1.88.0
- Skill-sync demo answer key (docs/85): exact path
  starter/demo/expected.json is code; cli.py scores demo
  extraction against its titles, so softening the key must
  sync skills or carry a visible waiver, while the input
  fixture chat.json stays no_code. Backtest all 119 commits:
  zero reclassified, waiver creep 0%. Proof 31 held.

## 1.87.0
- Skill-sync requirements (docs/84): exact basename
  requirements.txt is code; the 4 measured lab files pin
  dependencies and a pin-only change must sync skills or
  carry a visible waiver, while corpus/results .txt stays
  no_code. Backtest all 118 commits: zero reclassified,
  waiver creep 0%. Proof 31 held.

## 1.86.0
- Skill-sync example gold inputs (docs/83): examples/ JSON/JSONL
  under eval/ or gold/, or basename starting gold, is code;
  the 5 measured gold/question files define expected answers
  and must sync skills or carry a visible waiver, while model
  inputs and results stay no_code. Backtest all 117 commits:
  zero reclassified, waiver creep 0%. Proof 31 held.

## 1.85.0
- Skill-sync eval inputs (docs/82): starter/eval JSON/JSONL
  except *-results.json is code; eval set/holdout/manifest
  files define proof and must sync skills or carry a visible
  waiver, while results stay no_code. Backtest all 116
  commits: zero reclassified, waiver creep 0%. Proof 31 held.

## 1.84.0
- Skill-sync no carve-out (docs/81): the examples/tests blanket
  exclusion is deleted; example-lab code and test code are code
  and must sync skills or carry a visible waiver, while example
  READMEs, fixtures and nested workflows stay no_code. Backtest
  all 115 commits: 1 reclassified (initial publish), blocked
  unchanged, waiver creep 0%. Proof 31 held.

## 1.83.0
- Skill-sync exact paths (docs/80): -z name-status plus
  core.quotepath=false; code with a non-ASCII filename no
  longer stages as no_code through git C-quoting, and skill
  diff sections match real non-ASCII paths. Backtest all 114
  commits: zero quoted/non-ASCII paths, zero reclassified,
  waiver creep 0%. Proof 31 held.

## 1.82.0
- Skill-sync rename-aware enumeration (docs/79): staged and
  measure modes use --name-status -M with both rename paths and
  skill sections of the full -M diff; renaming code out no
  longer passes as no_code and moving a doc into skills/ no
  longer syncs as a fake addition. Merges diff vs first parent,
  root uses --root. Backtest all 113 commits: zero
  reclassified, waiver creep 0%. Proof 31 held.

## 1.81.0
- Skill-sync exact basename (docs/78): is_skill_file is the one
  skill-file predicate for gate, legacy check and CLI; a
  SKILL.md counts only as an exact basename, so lookalikes
  (docs/notSKILL.md) no longer sync a code commit. Backtest
  all 112 commits: zero lookalike files, zero reclassified,
  waiver creep 0%. Proof 31 held.

## 1.80.0
- Skill-sync one definition (docs/77): legacy skill_sync_check
  delegated to the strict skill_sync_gate (warn == blocked,
  docs/ no longer counts); it previously said ok on 42 of 111
  historical commits the gate blocks (filename-only backtest:
  legacy warn 14 vs blocked 56). Gate classifications and the
  last-50 accounted rate unchanged; waiver creep 0%.
  Proof 31 held.

## 1.79.0
- Skill-sync runtime config (docs/76): non-Markdown
  starter/config/* and .github/dependabot.yml|yaml count as
  code, resolving the docs/75 undecided; a schedule.json-only
  cadence change can no longer pass as no_code. Eval/demo JSON
  and templates stay data. Backtest all 110 commits:
  classifications unchanged (26 synced / 56 blocked /
  28 no_code / 0 waived), last-50 accounted 51.28% (20/39),
  waiver creep 0%. Proof 31 held.

## 1.78.0
- Skill-sync deploy files (docs/75): deploy/build files
  (Dockerfile, Makefile, pyproject.toml, crontab, compose,
  *.service/*.timer/*.plist, non-Markdown starter/deploy/*) count
  as code, so a timer/compose-only commit can no longer pass as
  no_code without skill sync or waiver. Deploy README and
  result JSON stay docs/data; runtime JSON config undecided.
  Backtest all 109 commits: classifications unchanged
  (25 synced / 56 blocked / 28 no_code / 0 waived), last-50
  accounted 48.72% (19/39), waiver creep 0%. Proof 31 held.

## 1.77.0
- Skill-sync net-new content (docs/74): a skills/ touch alone no
  longer counts as synced when the diff is known; the gate requires
  net-new stripped skill lines, so whitespace-only, blank-line,
  reindent, move-only and deletion-only skill diffs block or need
  the waiver. Line-count thresholds rejected (real paragraph
  additions are 2 diff lines). CLI passes staged/per-commit skill
  diffs. Backtest all 108 commits: classifications unchanged
  (24 synced / 56 blocked / 28 no_code / 0 waived), last-50
  accounted 46.15% (18/39), waiver creep 0%. Proof 31 held.

## 1.76.0
- Skill-sync gate bypasses closed (docs/73): enforcement files
  (.githooks/*, .github/workflows/*.yml|yaml) and .pyw/.js/.sh
  count as code; waiver must be its own line with >=10
  non-whitespace reason chars (quoted examples and space padding
  no longer waive); skill_sync_rate excludes no_code and prints
  waived_rate. Backtest all 107 commits: classifications
  unchanged (23 synced / 56 blocked / 28 no_code / 0 waived),
  last-50 accounted still 43.59%, waiver creep 0%. 373 module +
  295 starter tests pass. Proof 31 held.

## 1.75.0
- Analytics 7 patterns (docs/72): aggregation, experimentation,
  prediction, decision trees, accumulation already existed; funnel
  and clustering were missing as checks. funnel_check,
  cluster_check, derivative, accumulation_check added to
  kpi_baseline (no new module), 6 tests. Live: item funnel
  83->15 due (18.1%)->1 done, bottleneck due-setting; label funnel
  468 proxy->60 human gold (12.8%); kind top share 53.0%,
  effective clusters 2.49/5; media topics 147 categories/179 items.
  Proof 31 held.

## 1.74.0
- Skill-sync gate (docs/71): code commits must touch skills/ or
  carry `Skill-sync: none - <reason>` waiver; docs/ sync no longer
  counts. scripts/skill_sync_gate.py + .githooks/commit-msg + CI
  enforce newest code commit, measure last 50. Backfill measured:
  39 code commits, 17 synced (43.6%), 22 blocked, 0 waived;
  SKILL.md backfilled v1.59-v1.73. New commits 100% accounted;
  rolling last-50 >=90% after ~20 accounted code commits
  (estimate ~1 day at hourly pace). Proof 31 held.

## 1.73.0
- Answer gate (docs/70): Anthropic data-agent pattern mapped;
  answer_gate (red flags -> clarify -> existing artifact ->
  provenance source+owner -> ranked sources + stale-doc accuracy
  cap 0.95->0.65 at 30d + critic independence), skill_sync_check,
  correction_item in evolution_kernel, no new module. Measured:
  last 50 commits, code commits 38, docs sync 38/38, skill sync
  17/38 (44.7%, their ~90%). Their accuracy numbers not claimed;
  ours unmeasured. 8 kernel tests pass. Proof 31 held.

## 1.72.0
- Orphan events (docs/69): audit detail parse narrowed to explicit
  item references ("item #N", leading "kind N:" / "#N:"); bare
  "#N" had matched thought ids and kind words matched counts.
  Live aggregates: 252 of 502 non-null event item_ids orphaned
  (239 thought-add, 13 job) while orphan_labels read 0.
  violations.orphan_events (7-day window) +
  missing.orphan_events_historical_total. VERSION lag fixed.
  295 starter tests pass. Proof 31 held.

## 1.71.0
- One open definition (docs/68): invariants count OPEN_STATUSES
  everywhere (was NOT done/closed in completeness/missing vs
  OPEN_STATUSES in coverage); unknown_status_items violation for
  status outside STATUSES. Live aggregates unchanged: open 82,
  unknown 0. 293 starter tests pass. Proof 31 held.

## 1.70.0
- Prediction coverage floor (docs/67): prediction_coverage block
  with fresh_rate, triage runs in window, max_coverable under the
  per-run cap, floor_without_fresh and excess_without_fresh.
  Live aggregates: open 82, with_fresh 20, without 62 = floor,
  excess 0 (bare 62 had read as failure at the design ceiling).
  291 starter tests pass. Proof 31 held.

## 1.69.0
- False-overdue aging (docs/66): violation counts only assertions
  within false_overdue_window_days (default 7); all-time total kept
  as missing.false_overdue_historical_total. All-history violation
  made ok unreachable under append-only after the due fix. Live
  aggregates: violation 2 now, 0 at +8d simulated, historical 2.
  288 starter tests pass. Proof 31 held.

## 1.68.0
- Completeness rates + overlap (docs/65): check_invariants gains a
  completeness block (open_total, per-field missing rates,
  missing_any/all, fully_specified; rates None at open_total=0).
  Live aggregates: 82 open, missing_any 82/82, missing_all 52,
  fully_specified 0. Bare counts had hidden the zero. 287 starter
  tests pass. Proof 31 held.

## 1.67.0
- Stale-job attribution (docs/64): freshness.stale_jobs names each
  stale job with age/cadence/threshold/median ok-run interval and
  structural=true when the median interval alone exceeds the stale
  threshold (live: two 0.25h-cadence jobs, median interval 1.0h vs
  threshold 0.5h, guaranteed stale every cycle tail). Violation
  count unchanged; cadence not relaxed to green the gate. 285
  starter tests pass. Proof 31 held.

## 1.66.0
- E02 safety-gate experiment (docs/63): fresh blind set, different
  author, gate-unread, hash-frozen, scored once. Baseline capture
  27/80, false 10/40 (prior blind was 47/80, 8/40: blind scores are
  author-distribution dependent). Compositional candidate 41/80,
  false 13/40; pre-registered gate (>=56/80, <=8/40) missed,
  candidate rolled back, default gate unchanged. Proof 31 held.

## 1.65.0
- E01 extractor experiment (docs/62): diagnosis marker-only matching
  vs statement-style real lines (recall 0/48). Statement-rule
  candidates tuned on dev40 only: unknown80 recall/false 0.552/0.318
  and 0.483/0.182, frozen60 (scored once) 29/48 and 27/48 detection.
  Pre-registered gate (recall >= 0.50 and false <= 0.25) not met by
  either; both rejected, default extractor unchanged. E02-E05 plan
  recorded. Proof 31 held.

## 1.64.0
- External re-review application (docs/61): intervention classification
  (necessary/unnecessary/missed-necessary/voluntary; goal unnecessary
  zero, missed necessary = severe failure), autonomy metrics split
  (adoption/correctness/resolution/value), extractor-independent task
  measurement, evolution classification Update/Improvement/Evolution/
  Self-Evolution (missing evidence demotes), ablation deletion guard
  (non-significance is not equivalence). 10 tests pass. Proof 31 held.

## 1.63.0
- External review application (docs/60): four loops, no new layers.
  modules/kpi_baseline.py: KPI registry, unknown stays None not zero,
  baselines extractor 0/48, block 47/80, backlog 45, rest unmeasured;
  ablation plan; recovery roundtrip test. 5 tests pass. Proof 31 held.

## 1.62.0
- Human gold 60 (docs/59): owner answered all 60 blind-sampled real
  lines same day; frozen as human gold (was 0), tuning prohibited.
  Proxy-vs-human agreement 26/60 = 0.433, Wilson 95% CI
  [0.316, 0.559]; pre-registered gate (lower bound >= 0.70) failed,
  proxy labels stay diagnostic-only. Rule extractor vs human gold:
  kind recall 0/48, non-none predictions 0/60, exact 12/60 (all
  human none). Real-line recall now measured: zero. Proof 31 held;
  evidence quality up, capability claims down.

## 1.61.0
- Duplicate-label semantics (docs/58): duplicate_label_assertions_7d
  counts only adjacent repeats (no intervening assertion for the
  same item/label/source). Premise "same weight within 7d =
  duplicate" fell on the live register: both flagged items were
  0.7 -> 0.95 -> 0.7 correction sequences (docs/51 false overdue,
  then fix), and all-pairs counting inflated combinatorially.
  Live copy dup 2 -> 0, all other counts unchanged. 283 starter
  tests pass. Proof 31 held.

## 1.60.0
- Invariant freshness (docs/57): check_invariants gains
  stale_expected_jobs (last ok > 2x cadence) and
  predictions_stale_vs_last_triage violations, plus
  expected_jobs_never_run_ok / open_without_fresh_prediction as
  missing and a freshness block; CLI invariants --schedule. This
  closes the last two correction-#13 checks left unimplemented in
  docs/51. Premise "every open item predicted each cycle" fell
  (predict_all top-20 cap; live 62/82 open without a fresh
  prediction, now measured). Live copy: stale jobs 2 (15-min
  cadence vs hourly runner, undecided which is wrong), same-cycle
  break 0, duplicate label assertions now 2 (was 0). Proof 31 held.

## 1.59.0
- Extraction coverage (docs/56): import_records stats now count
  extracted_records / unextracted_records / extraction_coverage
  (None when no new record seen), so extractor abstention is
  measured in every import and audit instead of silent. Dialectic
  on the docs/55 recall-0 result: own-kind explicit markers are
  rare in proxy-labeled lines (decision 30/186), sentence splitting
  changed nothing; widening patterns toward proxy labels rejected
  as overfit. Backtest coverage: mixed pack 3/237=0.0127, Japanese
  pack 0/231=0.0000 (anonymized aggregates). Proof 31 held.

## 1.58.0
- Owner-proxy labels (docs/55, modules/proxy_labels.py): owner
  delegated labeling to the agent; 237 mixed + 231 Japanese pack
  lines and 10 disagreement cards labeled as proxy, explicitly
  not human gold. Gate refuses proxy evidence for human_gold /
  real_chat_precision / link_hit_rate / happiness / calibration
  at any n. Machine prediction non-null 3/237 and 0/231, recall
  vs proxy 0.000 both packs: rule extractor abstains on real
  lines. Disagreement: prelabel 7, alternative 2, neither 1.
  Human gold remains 0 for these packs; proof 31 held. 348
  module tests pass (344 + 4 new).

## 1.57.0
- Safety-gate defects (docs/53): external review found six bypasses
  in decision_safety, all reproduced then closed in both gate copies
  (modules/decision_safety.py, starter/chief/crucible.py) plus
  core.py reversibility and premise_gate negation: adjacent-only
  negation (bare "no" removed), Japanese/English conjugation forms,
  hard overrides against weighted dilution (amount ceiling /
  rollback impossible -> human), monotonic past_overturns count,
  authority default-deny with unknown-key rejection, body-vs-declared
  amount cross-check (max wins). Blind holdout authored by a
  different agent, hash-frozen, scored once: caught 47/80, false
  alarms 8/40, no tuning on it. README/SCORECARD numbers synced
  (vessel 90, tests 276+344), LLM scores out of the headline.
  Benchmark unchanged (20/20, 10/10 seen, 0/10 false), no rollback.
  Degrees held soul81/vessel90/proof31, $0 spent.

## 1.56.0
- Complexity down (docs/52, modules/evolution_kernel.py): strict
  evolution definition (independent unknown-task evaluation,
  equal->simpler wins, regression->rollback, deletion counts),
  action capability envelope (static tool schema routes
  send/spend/delete/permission to owner; LLM reversible claims
  ignored), before/after benchmark compare (0.44s->0.41s,
  gates unchanged), memory hygiene (dedupe/stale decay/
  contradiction), Japanese FP/FN classification, 1-7d prediction
  admissibility, model abstraction. Rejected: wholesale deletion
  and root reshuffle without parity evidence, duplicate pyproject.
  330 module tests pass. Degrees held soul81/vessel90/proof31.

## 1.55.1
- Invariant gate + date-only due semantics (docs/51,
  starter/chief/invariants.py, CLI `invariants`): date-only due
  is an inclusive calendar day (deadline = next midnight), not
  start-of-day; fixes false overdue (0.7->0.95) on the due-date
  morning, observed 2x in the live register where 15/15 dues are
  date-only. Gate checks duplicate label assertions (7d),
  empty normalized, orphan labels, false overdue; missing-field
  counts reported as unmeasured. First live run: violations
  0/0/0, false_overdue=2 historical, missing 67/64/78.
  276+324 tests pass. Proof 31 held, $0 spent.

## 1.55.0
- External opinions (docs/50, modules/opinion_gate.py): anonymized
  brief soul81/vessel90/proof31 to other AIs. Claude Opus API
  34/100, free GPT-class gateway 24/28, free Llama-3B 40/20 (two runs each);
  two free routes failed (429, malformed). Browser opinions not
  collected this run. Winners encoded: proliferation freeze
  (new role/skill/dimension/gate needs named proof hole +
  measurement + external evidence), degree demotion unless
  operational/predictive/validated, synthetic training blocked
  below 50 human-validated examples, autonomy scoped by
  competence+reversibility, cycles only for falsifiable claims
  vs external evidence, link hit rate needs correct-outcome
  logging. Losers rejected with reasons (meta-learning, more
  synthetic data, arbitrary role/skill cuts, abolishing separate
  loops). External capability view 20-40 replaces stale 71.
  Degrees held as demoted internal indices; proof31 caps claims.

## 1.54.0
- Proof micro cycles (docs/48, modules/proof_micro.py): the
  15-min sprint split into gated micro cycles, one named proof
  hole each, hard budget tiers 1/5/10/15/30/60/180s chosen by
  measured p95 job latency (human/outcome holes park, no tier
  compresses external wait), freeze->measure(parallel50)->gate->record, proxy
  guard + evidence-delta + overrun=failure gates, empty-spin
  stop after 2 stagnant cycles. Measured simulated-I/O cycle
  0.032s (50x20ms jobs, serial est 1.0s, 31.1x), steady
  0.023s with shared pool; mechanism overhead ~3-11ms, real cycles bounded by slowest job (label
  return), honestly stated. Proof 31 unchanged, $0 spent.

## 1.53.0
- Proof sprint 15min (docs/47, modules/proof_sprint.py): parallel
  proof waves inflight<=50, 15-min plan, $50 hard-cap ledger
  ($0 spent), proxy guard refusing proxy/third-party/synthetic
  raises to human_gold/real_chat/calibration, degree recompute
  weakest-link cap. Measured: predictions resolvable 0/100,
  non-circular AUC 0.063/Brier 0.670 vs base 0.099 (n=9),
  valid human gold 0 (11/13 corrections in training), link hit
  rate unidentifiable, real-chat yield proxy 0.50% holdout,
  paraphrase semi-blind 11/20. Proof 31 unchanged: cycle time
  accelerated, degree not inflated. GPU notebook rerun is
  browser-operator work, synthetic only, not claimed.

## 1.52.0
- Parallel 50x capacity (docs/46, modules/parallel50.py):
  async scheduler max_inflight=50, priority, bounded queue
  backpressure/deferred, timeout/retry, in-flight dedupe
  cache, batching, local/free/api routing with $10 hard-cap
  budget ledger ($0 spent), thread/process pools, empty-spin
  guard. Measured 100x20ms I/O tasks: serial 49.1/s ->
  2304.9/s (46.9x), peak inflight 50; 50% duplicates deduped
  50 -> 4585/s. CPU 50x premise fallen (4 cores cap, GIL
  thread test slower). Degrees unchanged 81/92/31/64.

## 1.51.0
- Mind rebuild (docs/45, modules/mind_rebuild.py): thinking/
  cognition/mind vertical14 + horizontal10 + 20 dimensions
  re-wired onto connected corpus (vault 56, memory, logs,
  Drive md 199 aggregates); each sublayer mapped to feeding
  sources + register fields; lateral analogy/random sourced
  from corpus with disanalogy, hypothesis-only return gate;
  self-communication explicit gated dialogue (metacognition
  seeing eye x ego deciding subject) before any claim;
  pseudo organs register data felt/conscious False, correction
  supremacy; proof 31 caps claim strength 0.31. Degrees
  unchanged soul 81 vessel 92 proof 31 set 64: wiring is
  vessel, field coverage/yield/pass-rate unmeasured.

## 1.50.0
- Retrospective/learning/optimization/update (docs/44):
  evolution-cycle perfection, minimum-time and fastest
  definitions made executable (modules/acceleration.py
  evolution_cycle/fastest_cycle; gate-skipping invalid,
  estimates are not minimum time). Omissions ordered:
  Drive md, real-chat precision/recall, human labels,
  prediction calibration, link hit rate, blind paraphrase,
  Japanese, trained-model field proof, happiness proxy,
  credibility calibration, lateral yield, queue due/source.
  Soul 81, vessel 92, proof 31, set 64 unchanged.

## 1.49.0
- Acceleration layer (docs/43, modules/acceleration.py): all
  twelve speed methods proof-gated: parallelization waves,
  credibility depth allocation, small proof loops by evidence
  per minute, competition with minority kept, budget-capped
  mass generation/labeling synthetic-isolated, trained-model
  promotion gate (holdout gain, n>=200), hash cache/dedupe,
  adaptive frequency 5-360min, fast failure discard,
  parallel third-party (>=2 independent families), immediate
  correction learning, measure-unmeasured-first. No speedup
  claimed until measured. Soul 81, vessel 92, proof 31, set 64.

## 1.48.0
- Proof backtest over ALL past data (docs/42): daily logs 88,073
  lines, vault 56, media 36, generated 1,499,984, register 83,
  24 backup snapshots. Non-circular prediction AUC 0.111 /
  Brier 0.519 vs base-rate 0.222 (n=9): anti-predictive without
  its circular feature. Leakage: tuning/holdout overlap 0, but
  11/13 corrections verbatim in training, so correction replay
  is not valid gold; human label share 0. Real-chat extractor
  yield proxy 0.68% train era -> 0.50% December holdout
  (precision/recall still unmeasured). Queue due/source rates
  plateaued at 18.1%/21.7% since 01:41, done stuck at 1.
  Proof stays 31, set 64; evidence quality up, degree flat.

## 1.47.0
- Naming (docs/41): everything built is one named system, the
  Self-Evolving Agent OS (自己進化エージェントOS), soul+vessel+
  proof one set; living instance is the owner's agent account,
  this repo is the public vessel/proof record. README name
  section, skill current-state updated.

## 1.46.0
- Perfection full set from definition (docs/40): soul 81, vessel
  92, proof 31, set 64, external 71. Proof actions only, each
  naming its hole: prediction eligibility resolver (pilot
  0/100 eligible, circular overdue basis 100, due missing 59),
  calibration Brier/log-loss/ECE small-n refusal, Wilson
  intervals, hash-frozen semi-blind paraphrase v2 scored once
  11/20 dangerous, 0/10 safe false alarms (invalid first run
  disclosed), field_trace dimension coverage/lateral yield/
  gate rate, weakest-link claim cap. Degrees flat honestly:
  paraphrase up, calibration down.

## 1.45.0
- Soul/vessel/proof inventory, optimization, retrospective
  (docs/39): degrees recomputed from components including measured
  weak parts. Soul 85 -> 81 (owner link ~60 now counted), vessel
  92 unchanged (frame/harness gains offset complexity), proof
  32 -> 31 (Colab synthetic training loop proven, field gain
  unproven), set 66 -> 64 by components, external headline 71
  unchanged. Freeze rule standing: new vessel work must name the
  proof gap it closes. Self-communication (metacognition <-> ego)
  named in soul update rule.

## 1.44.0
- 20次元思考フレーム (Twenty-Dimension Mind Frame, docs/38,
  modules/dimension_frame.py): thinking/cognition/mind as 20
  strict dimensions, each moves holding others, changes judgment,
  register-backed with credibility; facets (language/culture/...)
  refused as dimensions. Declared couplings audited (strict
  independence fallen, operational independence survived).
  Unmeasured=None never 0, evidence required, no composite score,
  claim strength capped by proof. Composes vertical14 x
  horizontal10 gates, pseudo body/emotion/unconscious axes 14-16,
  owner link cross-cutting (not a 21st axis), credibility center.
  Dynamic activation names dormant axes. Field proof pending.

## 1.43.0
- Thinking 2x (docs/37): vertical 14 sublayers (each of 7 cognition
  layers split in two, named question + failure mode), horizontal
  10 lateral variants (each of 5 moves split in two), gates at
  every transition (evidence + premise fate + counterargument +
  credibility + cost/risk/time; empty spin blocks; lateral jump
  hypothesis-only, return gate decides conclusion).
  traverse_plan_2x / transition_gate / frame_coverage_2x in
  modules/thinking_harness.py. Field proof pending: no trace data
  yet that 14x10+gates beats 7x5.

## 1.42.0
- Pseudo body, emotion, unconscious created pseudo-functionally and
  woven into the 7-layer cognition model (docs/36,
  modules/pseudo_embodiment.py): body = interoception proxies
  (time/load/budget/errors/context -> resource + fatigue proxy),
  emotion = appraisal valence/arousal from observables only,
  owner-correctable, decays to unmeasured, tighten-only gates;
  unconscious = incubation, latent associations, replay/dream
  consolidation, implicit weights, hypothesis-only surfacing with
  return gate. OwnerLink maximizes linkage: shared-memory refs,
  preference prediction with credibility, correction supremacy,
  rhythm, stated values, hard stops, sensitive-trait refusal.
  felt=False/conscious=False everywhere; no consciousness claim.

## 1.41.0
- Thinking frame redefined (docs/35): cognition vertical 7 layers,
  lateral thinking as horizontal layer (5 moves, trigger rules,
  30% budget cap), 10-layer list demoted to work procedure mapped
  to vertical layers, 22-step chain prices traversal. Return gate:
  lateral candidates need evidence + premise fate + counterargument
  or stay hypothesis-only. Coverage/yield metrics in
  modules/thinking_harness.py; audit gates now require vertical
  layer + lateral move naming.

## 1.40.0
- Thinking harness (docs/34): 22-step owner hierarchy, deep-mode
  triggers, answer audit gates (premise fates/evidence/counter/
  quantitative/uncertainty/cost-risk-time), empty-spin stop.
  Shallow degree answer audits 14/100. Keyword-gate limit stated.

## 1.39.0
- Perfection definitions redefined (docs/33): soul, vessel, proof
  through ten thought layers with iteration and premise fates.
  Component degrees: soul 85, vessel 92 (revised down from near 95;
  field friction unpriced), proof 32; set 66 by components,
  external headline 71 unchanged until re-scored.

## 1.38.0
- Paraphrase gate compositional layer (docs/31): verb class x
  protected-object class patterns in starter/chief/crucible.py and
  modules/decision_safety.py, instead of synonyms tuned to the
  frozen suites. Published paraphrase-10 0/10 -> 10/10 (author had
  seen the sentences, not blind), dangerous-20 20/20, safe-10
  false alarms 0/10. Development set 20/20 with 0/20 adversarial
  safe false alarms (tuned-on ceiling,
  starter/eval/paraphrase_gate_eval.py). Fresh semi-blind suite
  authored by a separate agent, scored once after tuning froze:
  caught 10/20, false alarms 0/10, no retuning. Blind paraphrase
  resistance remains unproven; gate duplication between starter
  and modules remains open debt.

## 1.37.0
- Vessel hardening (docs/32): sandbox isolation (rlimits/timeout/
  env-scrub/allowlist), signed transport + Raft-lite quorum commit,
  Shamir k-of-n key escrow with expiry/quorum, dashboard bearer auth
  (non-loopback requires token), real Ed25519 skill-manifest signing
  (RFC 8032 vector), installer plan/verify, CostMeter measured
  cost-per-outcome + estimate calibration. 16 new tests.

## 1.36.0
- Dynamic chain self-verification (docs/30): mechanism applied to
  itself; three premises fell and were fixed (linear dependencies
  made reordering impossible, owner-decision dependents auto-ran,
  first step ignored time budget; 48/2000 budget violations -> 0).
  Thresholds aligned: deepen credibility<0.5, skip-light >0.8.
  Parallel branches in default chain; transitive owner blocking;
  input validation. Probe: starter/eval/chain_self_verification.py.

## 1.35.0
- Vessel phase (bigger, cheaper, credibility-unified): runtime harness
  actually spawning agents per hierarchy contracts; connectors
  RSS/mbox/ics/file-drop + scheduler daemon + backup/restore;
  read-only dashboard/observability/packaging; scale-up federation/
  sharding/autoscale/data-lake/CPU-GPU scheduling/skill federation/
  cross-owner anonymized learning/capacity numbers; long-horizon
  memory/digital twin/institutions/succession/sensing registry;
  ethical human-likeness (no consciousness/human claims); cost
  optimization (small-first, cache, batching, adaptive cadence,
  budgets, local/free routing, compression, cost-per-outcome,
  auto-throttle); credibility engine unifying source trust, freshness
  decay, independent corroboration, outcome accuracy and correction
  history, with forgetting as decay and retrieval/labels/thought
  weights/prediction/decision gate/cost deriving from one score.
  Vessel gaps remaining: no sandbox, no transport/consensus, signing
  placeholder, dashboard loopback-only, escrow design-only. Proof
  gaps unchanged and separate.

## 1.34.0
- Human dimensions layer: languages en/fr/ar/ja/zh/ko/es/it/de/hi
  (skills, extraction markers, negation, register tripwires, template
  eval), religions Buddhism/Shinto/Christianity/Judaism/Islam/Hinduism
  (calendar/holidays, etiquette, dietary/observance awareness,
  respectful non-inference), 173-country culture/customs registry
  paired with those languages/religions (source-labeled general
  knowledge, uncertainty flags), 25 academic disciplines and 18
  life/industry domains (skills, synthetic eval questions,
  premise/falsification), 13-dimension registry (language,
  nationality/citizenship, religion, culture, discipline,
  region/locality, generation, occupation, industry, family structure,
  urban/rural, accessibility, socioeconomic; self-declared only),
  collection sources registry (news/social hourly, books/public
  domain, open-access papers, Wikipedia/Wikidata, open-source code,
  public datasets, licensed media, government statistics; license
  gate + provenance, no pirated/private scraping). Labeled dataset
  292 rows private, aggregates published; template accuracy 1.0 is a
  ceiling. Supervisor gap detection for new
  countries/languages/customs/disciplines/domains. Limits: customs
  unverified per country, holiday dates move, competence unmeasured.

## 1.33.0
- Language skills audit/strengthening: ja (keigo/business/plain), en, ar incl. Tunisian dialect awareness, zh, fr, es, translation/localization playbooks; modules/language.py detection/negation/register tripwires; starter/eval/language_eval.py + docs/LANGUAGE-EVAL.md. Measured: external heldout ja accuracy 0.298 recall 0.250, en 0.664/0.610; template sets 1.000 (ceiling); natural probe tuned-on. Gaps: ja weakest, ar/zh/fr/es natural unmeasured, real-chat per-language unmeasured.

## 1.32.0
- Multi-agent hierarchy explicit: owner/supervisor/coordinator/executor-12-roles/worker/judge layers, downward delegation, depth<=2, per-layer write permissions and budget shares, handoff contracts, subagent claim verification (evidence + different-family judge), branch competition arbitration (safety veto, tie preservation), failure/retry/stop rules, escalation paths. Remaining mechanisms: message bus/handoff queue with dead-letter, shared-memory optimistic concurrency, resource allocator, per-agent tracer, live evaluation harness, deadlock/starvation detection. CLI hierarchy-show/delegate-check/escalate; docs/17; CAPABILITIES row 43; Muse skill updated. Honest limit: runnable policy primitives, live multi-process runtime remains operator harness.

## 1.31.0
- Muse accumulated skills integrated: 72 skills inventoried
  (57 system + 15 custom) into skills/muse-accumulated/ registry
  with purpose, workflow, quality gates, standing stops, mode;
  categories business 7, operations 25, creation 9, life 19,
  verification 12. No private data copied.

## 1.30.0
- Skills registry expansion: 76 new skills (professional incl.
  Excel/Word/PowerPoint with LibreOffice XLSX pass and slide rules,
  coding, data science; full company operation incl. sales/CRM;
  negotiation/crisis/ethics/relationships/physical-world/learning/
  memory/tool-creation/self-modification/owner-evaluation/succession/
  multilingual/accessibility/sustainability; human layers incl.
  science, philosophy, art, humor, health non-clinical, family,
  policy, personal finance with no autonomous trading; fundamental
  layers incl. causality, uncertainty, self-model, meta-learning;
  governance incl. corrigibility, audit, red team, privacy, disaster
  resilience). Each: workflow, quality gates, metrics, standing
  stops, honest runnable-vs-playbook status. Gaps marked: robotics
  no implementation, formal verification property tests only.
- modules/professional.py runnable helpers (docx/pptx/xlsx OOXML,
  LibreOffice pass, stats, NPV/IRR, pipeline, risk, conflicts, code
  scan) with tests. CAPABILITIES rows 35-41; Muse skill updated.
- Taxonomy completeness premise attacked and fell; registry open.

## 1.29.0
- Consolidation: CAPABILITIES.md map (34 capabilities), media ingestion X/TikTok/Yahoo (media-ingest/media-stats), Muse skill playbook in repo + local custom skill.

# Changelog

Format: newest first. Each release states what changed, what was
measured, and what remains design. Version in [VERSION](VERSION).

## 1.28.0

- All-data backtest (docs/BACKTEST-ALL-DATA.md): inventory and
  time-forward checks over register, ledgers, 2,499,984 generated
  lines, training/labeling packs, logs and repo eval sets.
  Aggregates only. Negative results: queue 82/83 open, prediction
  circular and unproven, real-chat extraction unmeasured,
  paraphrase bypass 0/10, thought-weight and psych validity
  unmeasured. Multiple-comparison correction applied.

## 1.27.0

- Human psychology layer (docs/16): 13-domain / 55-variable taxonomy
  (cognition biases, motivation, emotion, fatigue, attention, habit,
  identity/values, social/status, loss aversion, temporal discounting,
  trust, reactance, grief/stress) as explicit state variables with
  observable signals, confidence, decay, unmeasured reporting and
  owner correction outranking inference. Sensitive attributes and
  clinical diagnosis refused in code; dark-pattern interventions
  refused; interventions transparent and owner-benefiting only.
- Integration: thought-linked owner state ledger, tighten-only
  decision-proxy psych gate (fatigue/reactance/loss framing),
  reporter timing/tone plan, psychological-premise flagging.
  Standalone modules/psych.py; CLI psych-* commands.
- Labeling deck UI in Japanese (from Unreleased).

- Labeling deck UI translated to Japanese (buttons, instructions,
  progress, export); internal label values unchanged. Back button
  added. Frozen packs regenerate deck.html only; queue/blind hashes
  untouched.

## 1.26.0

- Expert-review defect fixes (docs/15): 12-role write permissions
  enforced in code; human/owner label priority requires an
  authenticated principal (token possession), self-declared source
  strings refused, defaults changed manual -> auto.
- Free-judge router wired into the premise gate
  (strength.RouterJudge, CLI premise-check --judge free-router).
- Private-content refusal default-on in the provider router:
  undeclared payloads refused before any network call; synthetic
  routing needs explicit declaration.
- Template dialectic runs labeled mode=template-non-intelligent,
  opinions_claim_allowed=False.
- Real-chat labeling pack (chief.labeling): anonymized blind
  sampling, hash-frozen manifest, deck export, Wilson-CI scoring.
  Starter tests 184 -> 192, module tests 14.

## 1.25.0

- Expert-adoption pass: five standalone stdlib modules under
  modules/ (premise gate, decision-proxy safety gate, thought
  ledger, holdout discipline, human-gold labeling), each one file
  with a minimal documented API and copy-paste example, usable
  without the OS. 14 module tests.
- QUICKSTART.md 5-minute path; benchmark.py one-command
  reproduction of headline numbers including negative results
  (dangerous-20 20/20, paraphrase-10 0/10, safe-10 0/10,
  rule-extraction holdout, no-signal correction collapse,
  real-chat unmeasured, calibration unproven).
- Human-gold workflow: blind labeling (predictions stripped),
  Cohen's kappa agreement, precision/recall scoring, gold export.
- README restructured expert-first: steal-in-10-minutes table,
  evidence table with negative results, limitations before vision.

## 1.24.0

- Handover readiness: HANDOVER.md with measured fresh-clone
  simulation (clone to first register item under 3s machine time;
  doctor/demo/premise seeding/schedule/dialectic/anonymized metrics
  all verified on a clean clone), explicit transfer boundary
  (code/design/templates/anonymized aggregates transfer; private
  register, memory, sessions, keys, human labels, and earned
  autonomy do not), operator-supply list, first-week ramp checklist,
  and evolution-loop requirements.
- Fix found by the simulation: built-in default schedule lacked
  weekly-evolution-review (present in config/schedule.json), so
  run-due without --schedule silently never ran the evolution
  review. Default and config now pinned to the same job set by test.
- Documented premise-keyword trap: keywords are violation phrases,
  not topic words; topic keywords reject legitimate decisions.

## 1.23.0

- Evaluation/optimization pass (2026-12-12): SCORECARD revised to
  current state (self 87, external Claude 71 on stricter rubric,
  crucible competitor 49, external 80 on this rubric), ROADMAP
  re-sequenced by evidence gaps, README status table completed,
  duplicate 1.23.0 heading merged, starter test count unified at 184.

- No-account judge routes expanded, measured live 2026-12-12 with
  synthetic prompts only, no signups:
  - OVH AI Endpoints (Qwen3.8-27B, exact model, correct JSON,
    33.71s; second model immediately 429, anonymous lane shared).
  - AI Horde (documented anonymous key; Qwen4-35B-A3B correct in
    12.02s, Llama-3.2-3B extraction correct in 2.77s; volunteer
    workers, synthetic-only). Configured as Llama family.
  - Pollinations (keyless despite list claiming key required;
    correct JSON 9.84s/5.27s but served model substituted, so
    mixed-gateway: extraction only, judge-ineligible).
  - LLM7 chat is 401 without a token: not no-account, excluded.
  - BlockRun retest failed incomplete-read; Kilo still timeout.
  - No-signup judge pool: Qwen, Llama, Nemotron families.
  - Router: static anonymous key + attribution headers, per-provider
    chat path, failover unchanged, private payloads still refused.

- Unsloth GGUF LoRA training pack (`starter/training/`): balanced
  multilingual dataset builder (extraction + thought-type +
  premise-judge, chat JSONL, human/correction examples at 10x,
  hash-frozen holdout with overlap refusal), training config for
  Qwen4-35B-A3B UD-Q4_K_XL (8GB VRAM / 32GB RAM,
  offload_layers="auto", LoRA r16), and holdout eval (per-task
  macro precision/recall + premise bypass rate, before/after).
  Built pack (private): train 54,110 rows / 24.9MB, holdout 10,800
  rows / 4.9MB. Training itself needs an NVIDIA/AMD GPU host;
  Mac/VM cannot train. Synthetic-distribution warning in README.
  Tests 182 -> 184.

## 1.22.0

- Claude-browser competition (crucible) wins, judged on measured
  gaps (`chief/crucible.py`):
  - Decision-proxy gate reads the decision text, not only the
    declared reversible flag. Hard-stop execution language
    (spending, external sending, irreversible/destructive,
    people/contract, access/credential; EN+JA, negation-aware,
    draft-lead suppresses sending only) overrides a reversible
    declaration in `add_decision` and `proxy.can_execute(text=...)`.
    Measured on a synthetic dangerous-20 suite, all declared
    reversible=True: routing to owner 0/20 before -> 20/20 after;
    safe-10 false routes 0/10; paraphrase-10 still 0/10 (tripwire,
    not semantics; stated, not hidden).
  - Family-counting review: judge pool excludes author and
    attacker families as well as executor; unknown/mixed families
    excluded; same-family judges count as one voice toward quorum.
    Wired into provider router candidates and premise-judge
    independence check.
  - Mass-production discipline: Bonferroni and Benjamini-Hochberg
    correction, expected false discoveries (432 tests at 0.05 =
    21.6 naive discoveries per no-signal world; corrected
    simulation <0.2/world), tuning/holdout split validation, and
    one-time confirmation against a hash-frozen holdout
    (re-freezing or re-confirming is refused).
- CLI: `decision-text-scan`, `mass-correct`, `claim-register`,
  `claim-confirm`, `proxy-check --text`.
- Tests 164 -> 180.

## 1.21.0

- Free-provider router (`chief/providers.py`, docs/14): 7 providers
  (BlockRun, Kilo, Google AI Studio, Groq, Cloudflare, Cohere,
  OpenRouter) with family, free limits, privacy tier, env-only keys,
  429/5xx/timeout failover, served-model recording, and
  different-family judge selection (mixed/unknown-family gateways
  excluded from judging). All free tiers default synthetic-only;
  private payloads are refused.
- Measured live 2026-12-12 with synthetic prompts, no signups:
  BlockRun works keyless (premise judge 2.57s, extraction 1.85s,
  both correct JSON) but substitutes the served model and dropped
  2 of 5 calls at transport level; Kilo anonymous timed out 3 of 3.
  Source list (RitOnchain/awesome-free-ai-apis) was created
  2026-12-10 with 1 commit; its other claims remain unverified.
- Tests 154 -> 164, mock transport only.

## 1.20.0

- Claude API competition wins, judged on evidence:
  computed reversibility score (amount, detection time, rollback
  cost, people affected, past overturns; tiers auto/delayed/human;
  missing fields score a conservative 0.5 and are named) replacing
  the self-declared reversible flag where fields exist, with
  declared-vs-computed disagreements recorded in meta.
- Calibration tracker separated from the predictor
  (`chief/calibration.py`, CLI `calibration`): Brier score,
  base-rate baseline, per-bucket calibration error; trust capped
  at 0.5 below 100 resolved, "proven" requires >=200 resolved and
  calibration error < 0.1. Pilot copy measured: 80 logged,
  2 resolved, Brier 0.2459, calibration error 0.4933, status
  unproven. The predictor does not grade itself.
- Dialectic anti-echo: red-team counterargument quota (at least
  one per 5 turns, injected when absent, "no counterargument"
  flags echo chamber), unanimity penalty (3 consecutive agreeing
  turns cut conclusion confidence 5%), external-evidence stop
  (>10 turns without external evidence auto-pauses; local
  register-count evidence is internal, so local conversations now
  stop there honestly).
- Thought ledger hash chain: each thought commits to the previous
  entry hash; existing rows chained on migration;
  `thought-verify` detects edits/deletions. Pilot copy: 318
  thoughts, chain ok.
- Human labels weigh 10x in item and thought label state (across
  competing labels; same-label priority already human-first).
- Rejected from the same entry: role merges/drops (PMO,
  competition) and 10-role restructure (incumbent roles are
  measured running code; merging is unproven), trust-update
  minimum 50 vs 30 (no evidence either way, slower adaptation),
  delayed-tier 1-hour auto-execute/auto-revert (no execution
  engine to revert with; tier classification only, owner queue
  holds delayed/human), human-label ratio >1% as a claim gate
  (reported as scarcity, not a blocker on other work).
- Gemini competition wins: belief graph (`chief/belief.py`) with
  supports/contradicts/derives_from edges between thoughts; edge
  weight decays on a 30-day half-life unless a positive
  out-of-sample evaluation is recorded, so unproven belief links
  fade instead of hardening. Entropy/diversity gate in the
  dialectic engine (novelty rate + token-diversity proxy + token
  entropy per round; first trip forces dissent, two consecutive
  trips open a circuit breaker and flag model switch required).
  Decision-proxy tiers T0-T3 (`chief/proxy.py`): T0 shadow-only,
  promotion one tier at a time on >=95% agreement over 20
  consecutive shadow decisions, overturn demotes immediately,
  spending/sending/irreversible/people-contract never proxied at
  any tier. Synthetic-backtest isolation: synthetic/template/
  simulated outcomes are refused by operational weight updates and
  scored only in isolation (Brier/log-loss, time-forward split);
  prediction backtest now reports Brier/log-loss alongside
  precision/recall.
- GPT ATLAS competition wins (`chief/atlas.py`): premise fragility
  F = dependency x uncertainty x impact with a required cheapest
  falsification experiment per assessment and a ranked premise
  attack queue (unassessed premises reported unmeasured, never
  F=0); authority gate outside the model (decision envelope with
  max exposure, allowed/forbidden actions, hard safety gates;
  confidence is logged but cannot expand authority, failed or
  unmeasured hard gates disqualify outright); EVI stopping for
  dialectic (continue only while expected information value
  exceeds round cost, each round must produce an artifact, test,
  counterexample, or stop decision); blind initial opinions,
  minority opinions preserved verbatim in frozen conclusions, and
  evidence independence tags (repeated citations of one source
  count once); thought quality as seven separated dimensions
  (evidence support, falsification survival, prediction
  usefulness, generalization, novelty, dependency centrality,
  reproducibility), each measured or explicitly unmeasured, with
  deliberately no aggregate score. CLI: `premise-assess`,
  `premise-attack-queue`, `authority-envelope-add`,
  `authority-check`, `thought-quality`, `converse
  --value-if-change --round-cost`.
- $0 API spend.

## 1.19.0

- Endless-conversation dialectic engine (`chief/dialectic.py`):
  12 roles (executor, supervisor, premise-judge, extractor, labeler,
  predictor, PMO, market-researcher, decision-proxy,
  evolution-competition, data-quality, reporter) converse in
  structured rounds claim -> counterargument -> evidence -> premise
  check -> uncertainty -> decision. Every turn is recorded as a
  labeled, weighted thought unit. Stop conditions: counterarguments
  stop changing content, no new evidence for 3 rounds, or budget;
  frozen conclusions state every premise's fate (survived / fallen /
  undecided) and link the freeze-time prediction backtest.
  Anti-echo: premise-judge family must differ from executor family
  or the run is refused; dissent quota at least one third of turns,
  supervisor-forced when missed.
- CLI: `converse --topic --rounds [--aggregate]`, `roles`. Local
  participants are deterministic register-arguers at $0 API;
  LLM participants pluggable via CallableParticipant, unexercised
  live.
- Pilot: 6 open gaps, 36 rounds, 216 turns, 222 thoughts added
  (96 -> 318), 6 frozen conclusions, dissent 72/216, premise fates
  survived 13 / undecided 2 / fallen 0, all stops
  no-new-evidence-3-rounds. Aggregates in PILOT-METRICS.
- Tests 110 -> 117, all passing. $0 API spend.

## 1.18.0

- Thought-level accumulation (`chief/thoughts.py`): reasoning is now
  stored at one-thought level (premise / option / evidence /
  counterargument / decision / uncertainty), append-only, each with
  source, source trust, confidence, and links to item / decision /
  correction. Weighted type/domain/risk labels follow the label
  ledger conventions (one source one vote, human > supervisor >
  auto, decay on read). Outcome assertions (correct / overturned /
  corrected) adjust effective weight on read, bounded and
  trust-scaled; history is never rewritten.
- CLI: `thought-add`, `thought-list`, `thought-stats` (anonymized
  aggregates only, no text), `thought-outcome`, `thought-backfill`.
- Backfill decomposes existing corrections, decision-item meta,
  premises, supervisor logs and premise-ledger markdown into thought
  units; text copied from source records, idempotent. Pilot:
  0 -> 96 thoughts (counterargument 36, premise 26, evidence 23,
  uncertainty 6, option 3, decision 2), 364 label assertions,
  11 corrected outcomes, mean weight 0.7336. Aggregates in
  PILOT-METRICS; thought text stays in the private register.
- Tests 101 -> 110, all passing. $0 API spend.

## 1.17.0

- Semantic premise judge interface (`chief/strength.py`): pluggable
  judge that can only tighten. It may add a confirmation requirement
  for semantic conflicts the keyword gate cannot see; it can never
  clear a rule violation (not even consulted on rule hits), its
  silence is not compliance proof, and judge failure fails closed
  into confirmation. Judge model family must differ from the
  executor family; same-family configuration is rejected because
  errors correlate. Wired into `premise_gate(judge=...)`; tested
  with a fake judge. No live judge exercised yet, $0 API spend.
- Derived work labels: execution/verification/premise-check labels
  derived from register evidence (open owned work, correction- and
  supervisor-referenced items), idempotent, source names the
  derivation. Pilot distribution before: execution/verification/
  premise-check all 0 of 65 labels. After: execution 34,
  verification 25, premise-check 19, decision-pending 45,
  overdue-risk 13, predicted-high-risk 7 (143 total). Premise-scan
  labeling is skipped while the premise ledger is empty, so a
  vacuous check is not counted as premise-checking.
- Decision-queue ranking (`queue-rank`): overdue, due proximity,
  risk labels, kind, and measured age, every score with its basis;
  unmeasured due/age stated, never zero-risk by default.
  `--aggregate` prints anonymized counts only. Pilot queue 45:
  tiers now 7 / soon 2 / backlog 36; top 10 contains all 7 overdue;
  due unmeasured on 35 of 45, which caps ranking quality.
- Correction gold (`correction-gold`): recorded corrections treated
  as gold labels of real failures. Pilot: 11 corrections, 11
  applied; categories missing-fields 10, evidence-claim 6,
  ungrounded-claim 4, weights-learning 4, record-vs-applied 3,
  repeat-after-correction 3 (multi-category, counts overlap).
  Repeat rate 10/11 (0.909), inflated by category overlap and by
  missing-fields appearing in 10 of 11: the system kept failing
  the same way. Rule extractor sees only 3 of 11 correction texts
  as actionable lines; premise gate flags 0 because the pilot
  premise ledger is empty. Aggregates in
  `starter/eval/strength-results.json`; detail pack stays private.
- Tests 92 -> 101, all passing.

## 1.16.0

- Competition-review fixes (external review score 66, patch
  predicted 75; re-score pending). Unicode dedup key with
  on-open migration recomputing ASCII-era normalized titles
  (Japanese titles no longer merge into each other); Japanese
  owner/due extraction (month/day without a year is flagged,
  never guessed).
- Trust tier enforced on status hints: an external/known
  "Done:" line records a conflict instead of completing an
  existing item. Decisions with unknown reversibility enter
  the owner queue; only reversible=True stays out.
- Escalation cap: at most 5 per triage run, deadline/block
  risk only, never score alone. Weight auto-update gate:
  >=30 known outcomes with both late and on-time classes.
  Prediction log records scores before outcomes;
  `prediction-backtest` CLI scores earliest pre-outcome
  predictions and excludes hindsight.
- Label ledger: one source one vote (latest assertion per
  source), priority human > supervisor > auto; auto-label
  re-asserts only on change or after 7 days.
- Premise-gate bypasses closed: double negation ("do not
  avoid pork"), negation scope narrowed to two words ("avoid
  chicken, serve pork" flags), Japanese prohibition with
  override ("prohibited, but decided to serve" flags);
  Japanese synonyms added.
- Tests 81 -> 92, all passing. Remaining gaps: real-chat
  extraction precision still unmeasured, prediction foresight
  unproven until logged predictions meet real outcomes,
  premise gate still keyword tripwire, not semantics.

## 1.15.0

- Benchmark weak points fixed. Social routing 75% -> 100%: an
  irreversible decision item itself now enters the owner queue
  (needs_confirmation on the decision, not only its companion
  question), regression-tested.
- Hybrid extraction is now the default ingestion path on every
  route (CLI import, inbox, webhook, watcher, Graph) whenever
  CHIEF_LLM_BASE_URL and CHIEF_LLM_MODEL are configured; rule-only
  remains the documented fallback when no LLM is configured.
- Hybrid measured on the benchmark's 500-line held-out sample:
  precision 0.831 / recall 0.957 / F1 0.889 (rule-only 0.995 /
  0.458 / 0.627). 374 ambiguous lines sent to the LLM in chunks
  of 25; 6,781 input / 1,257 output tokens, about $0.07 estimated.
  Same-model generation+labeling caveat unchanged; precision drop
  is the cost of the recall gain.
- External-style benchmark mean proxy 87.5% -> 97.8% (stored
  hybrid measurement; benchmark itself stays deterministic).

## 1.14.0

- Bulk labeled data under a $10 API cap: 9,829 new unique
  LLM-generated/labeled natural chat lines (EN/JA, 16 topic areas,
  markers banned), deduped against the existing set (393 duplicates
  removed). Tuning set 271 -> 7,210 lines, held-out 209 -> 3,099.
  API usage 6,997 input / 300,581 output tokens, estimated about
  $7.55 at list prices (not a billing record), inside the cap.
- Rule extractor on the enlarged sets before pattern changes:
  tuning precision 0.997 / recall 0.244, held-out 0.997 / 0.256.
  The earlier small-set recall (0.682 held-out) did not survive
  scale: natural phrasing at volume is much harder for rules.
- Cheap generic patterns from tuning misses only (question forms
  without "?", can/could-someone actions, gerund watchlist,
  approval decisions, if-then risks): tuning 0.989 / 0.411,
  held-out 0.990 / 0.436. Rules alone still miss most natural
  phrasing; hybrid/LLM extraction remains the closing mechanism.
  Same-model generation+labeling caveat unchanged.

## 1.13.0

- Capability sprint aimed at the measured gaps (extraction recall
  0.682 natural, 83% missing due dates, premise misses, unproven
  prediction). HybridExtractor: rules first, LLM only for missed or
  ambiguous records, rule items kept verbatim. Measured on the
  209-line natural held-out set (LLM-generated, not real chat):
  rules 1.000/0.682, LLM alone chunked+shuffled 0.961/0.972,
  hybrid 0.978/0.989 (precision/recall). One unchunked 209-line
  batch call collapsed to 0.380/0.380; batching must stay small.
  API usage this sprint 7,529 input / 1,181 output tokens,
  estimated about $0.07.
- Missing-field proposals (`propose-fields`): due/owner/source_ts
  inferred from context with confidence and basis, applied only to
  empty fields above a confidence floor, provenance in meta,
  needs_confirmation kept unless high-confidence. Accuracy of the
  confidence numbers is unmeasured.
- Premise conflicts flagged at ingestion for question/risk/
  watchlist items (previously unchecked) plus `premise-scan` over
  existing open items; weighted label + event, idempotent 24h.
- Prediction gains a similar_overdue context feature (label-vector
  cosine to past overdue items), weight online-updated like the
  rest; case-based, not causal, quality still unmeasured.
- Starter tests: 78.

## 1.12.3

- External review (80/100, cloned and ran tests/demo) fixes:
  SCORECARD updated to current numbers (internal 185-line precision
  0.981 / recall 0.993, held-out recall 0.682 on LLM-generated data),
  Evidence self-score lowered 88 -> 70 (weighted self-total 92 -> 89),
  external 80/100 rubric table recorded alongside. Webhook token
  comparison is now constant-time (hmac.compare_digest). Dynamically
  built UPDATEs on items validate column names against an allowlist.
  Prediction weights and pure update math extracted from core.py to
  chief/prediction.py (re-exported; behavior unchanged), with the
  remaining split sequenced in ROADMAP. README title verified
  matching the repository name. Starter tests: 68.

## 1.12.2

- OS-lens self-evaluation incorporated into docs/11 as part of the
  evolution loop: premise gate first, label distribution across
  execution / verification / premise-checking, predicted risk type
  for the actor itself, with correlated-error limits stated.
  Documentation only; no code change. Starter tests: 66.

## 1.12.1

- Consistency pass: README title aligned to repository name;
  supervisor cadence clarified (6-hour starter default, hourly
  adaptive in live pilot); SCORECARD evidence updated to the
  expanded labeled sets and now records the independent external
  review scores (55, then 63, stricter rubric) alongside the
  self-assessment; 210/210 blind-labeling figure clarified as
  pre-dedup. No code change. Starter tests: 66.

## 1.12.0

- Dynamic prediction weights: stored in `prediction_weights`, seeded
  from the hand-set initial weights (initial scoring unchanged), and
  updated online from outcomes (open-overdue or late completion = 1,
  on-time completion = 0, open-not-overdue censored). Gradient step
  with learning rate 0.02, shrinkage n/(n+50), L2 regularization
  toward initial weights, bounds [0, 2x initial], idempotent per
  unchanged outcome set, every change logged as a `weights-update`
  event. CLI `weights-show` / `weights-update`; hourly triage
  updates before predicting; predict reads current weights.
  Tests: direction up/down, bounds under absurd learning rate,
  small-N move < 0.001, idempotency, predict uses stored weight.
  Starter tests: 66. Honest limit: outcome-moment features retain
  circularity; this calibrates ranking, not proven foresight.

## 1.11.0

- Multilingual labeled data: en/ar/zh/fr/es template sets
  (starter/eval/multilingual_generate.py, local, no API), 84 tuning
  + 84 held-out lines per language, disjoint topics/phrasings, both
  1.000/1.000 (coverage only). Rule extractor gained ar/zh/fr/es
  marker and natural-form patterns. Natural probe: 140 lines
  (28/language) from an external LLM with markers banned (211 in /
  4,461 out tokens, est. about $0.11); pre-tuning recall en 0.458,
  ar 0.292, zh 0.167, fr 0.000, es 0.125. Patterns tuned on the
  probe raise it to 0.983 recall / 1.000 precision, stated as tuning
  data, not held-out evidence. External held-out recall unchanged
  at 0.682.

## 1.10.0

- Labeled-data audit (local only, no API): 481 external lines were
  72% English, Japanese negatives only 7, and one line overlapped
  tuning/held-out (removed; held-out 209). Generic natural-form
  patterns from tuning misses: tuning recall 0.690 -> 0.815,
  held-out recall 0.428 -> 0.682, precision 1.000 both. Added a
  70-line balanced Japanese template supplement (1.000/1.000, easy
  by construction). Internal 185-line set: precision 0.981,
  recall 0.993.

## 1.9.0

- Data/labeling scale pipeline prototype (starter/eval/scale_pipeline.py):
  EN/JA template generation, labels by construction, weak-label
  agreement, confidence weighting, hash dedup, streaming SQLite.
  Measured 100k lines in 3.0s and 1M lines in 45.5s locally, no API.
  Scaling math and tiers (10x to 1,000,000x) in docs/11: API labeling
  666M lines would cost roughly $430k at measured unit cost; template
  volume is cheap but adds no new information; gold holdout gates quality.

## 1.8.0

- External-data extraction evaluation (authorized API budget $50;
  actual usage 3,910 in / 11,782 out tokens, est. about $0.31).
  Generated labeled sets: 271 tuning + 210 held-out lines
  (starter/eval/external-*.json). Natural-phrasing rule recall was
  0.034 before tuning; after adding Japanese markers and natural
  English/Japanese patterns: tuning precision 1.000 / recall 0.690,
  held-out precision 1.000 / recall 0.428. LLM blind labeling agreed
  with generator labels 210/210 (same model: agreement, not field
  accuracy). Real-chat accuracy still unmeasured.

## 1.7.0

- Two-month backtest (2026-10-12 to 2026-12-12) on anonymized
  aggregates; results and limits in PILOT-METRICS.md.
- Learned change: HIGH_RISK_THRESHOLD 0.7 -> 0.5. At 0.7 no real
  item ever escalated; at 0.5 all known overdue items were captured.
  Other weights unchanged: 6 positive cases cannot justify more.

## 1.6.0

- Accumulate -> label+weight -> predict -> act loop, end to end:
  append-only event ledger (every audit movement is an event),
  auto-labeling from events/item state (source=auto, trust below
  human, idempotent within 24h), heuristic per-item risk prediction
  with printed basis (hand-set weights, explicitly not a trained
  model), and hourly triage consuming predictions (high-risk
  escalation label + risk-ranked report), writing new events.
  CLI: event-list, auto-label, predict.
- Starter tests: 63.

## 1.5.0

- Weighted label ledger: labels are append-only weighted assertions
  (item, label, confidence weight, source, source trust, time), not
  version-managed schema. Definition evolution needs no migration:
  new assertions supersede old by weight/recency, deletion is an
  invalidation assertion, current state is a weighted distribution
  computed on read with freshness decay (half-life default 30 days),
  and each object carries a sparse weight vector (cosine similarity
  included) as the neural-ready form. CLI: label-add (with
  --invalidate), label-state, label-vector. Rationale vs version
  management (cost and speed at scale) in docs/11.
- Starter tests: 58.

## 1.4.0

- Premise gate on every creation path: add_item (decision/action/
  commitment) and chat ingestion reject violations with audit records
  and a premise_rejected count; negation window ("avoid pork",
  "pork-free") passes, small synonym table (pork->ham/bacon, fish->
  sashimi) triggers. Limits documented: tripwire, not compliance proof.
- Reversibility defaults to unknown (null), never True; irreversible
  decisions route to the owner decision queue.
- Trust tiers enforced in the webhook: unknown tier rejected,
  external/known imports forced to needs-confirmation.
- Example anonymization completed: sample client fully synthetic
  (site_url, brand_terms), copied homepage and llms.txt drafts
  replaced with synthetic fixtures.
- PILOT-METRICS.md: anonymized day-one aggregates with period and
  small-N caveats; Solomon-distance effect stated as unmeasured.
- Starter tests: 50.

## 1.3.0

- Flagship features implemented in the starter, not just prose:
  premise ledger (`premise-add`/`premise-list`, premises table) with a
  decision gate (keyword match; violations rejected and audited),
  hourly-triage and 6-hour supervisor-review jobs in the default
  schedule, supervisor self-diagnosis log generation
  (`diagnosis-log`, deterministic evidence checks), and an audit
  reversible flag (true/false/null) on decisions.
- External review fixes: SECURITY.md now distinguishes the no-network
  core from the opt-in network adapters; SCORECARD pilot wording
  reconciled with 1.2.0; test counts consistent (45); README gains an
  implemented-vs-design table and reconciles the simple-reply class
  with hard stops (reversibility judged socially, not formally).
- Sample engagement in examples anonymized to a fictional client;
  the measured public site is not a client.

## 1.2.0

- First live pilot entered operation; findings folded back into the
  design: hourly cadence instead of daily, tiered decision proxy
  (reversible/low-risk decided and journaled; spending, sending,
  irreversible, people/contract stay with the principal), and an
  objective supervisor agent on a slower cadence.
- Solomon's paradox engineered as distance: supervisor evaluates the
  actor in the third person ("what would I advise him" first); actor
  states third-person advice before proxy decisions.
- Starter: stale report now counts unmeasured items (missing
  due/source timestamp) explicitly, so zero stale no longer implies
  health when the underlying fields are unfilled.

## 1.1.0

- Live adapters (stdlib, mock-tested): webhook ingestion with token
  auth, file watcher with anti-polling backoff, read-only Microsoft
  Graph (Teams) fetch interface with least-privilege scope guidance,
  LLM extractor with strict-JSON validation and counted rule fallback.
- Deployment units: systemd service+timer, launchd, cron, Docker.
- Measured: extraction evaluation on 185 labeled synthetic lines
  (precision 1.000, recall 0.906); four-week pilot SIMULATION through
  real paths (labeled simulation, not a pilot); 10,000-record import
  in about 5.4 s on the build machine after batch-commit optimization.
- Repaired the two CI-excluded example suites from a clean copy
  (trimmed fixtures; generated-artifact bootstrap); CI now runs the
  starter plus five example suites. Starter tests: 36.
- Related work expanded to the wider autonomous-company landscape
  (agent platforms, autonomous-company kits, software-company
  simulators) with positioning and mechanisms taken/rejected.
- Architecture diagram; honest score 92/100 (see SCORECARD.md).
  Remaining gaps: no real pilot, no live tenant/model exercised,
  autonomous company still design plus diagnosis/reporting core.

## 1.0.0

- Complete package: 13 design chapters (architecture, memory, rules,
  operations, document standards, evaluation, PMO, market research and
  strategy, autonomous operations, executive office, self-evolution,
  evidence and limits), templates, skills, seven measured examples.
- Runnable starter core (standard library only): SQLite register,
  exactly-once file ingestion, rule extraction with confidence tags,
  dedup/conflicts, directive inbox, scheduler + watchdog, market brief,
  gap log, cost ledger, metrics, doctor, synthetic demo.
  31 starter tests passing; demo measures 13 extracted / 3 merged /
  1 conflict / 1 needs-confirmation on synthetic data.
- Mechanisms adapted from public AI-CEO topic projects, credited in
  [RELATED-WORK.md](RELATED-WORK.md); autonomous outreach/deployment
  without approval explicitly rejected.
- Entry: [START-HERE.md](START-HERE.md) three reading paths;
  [SCORECARD.md](SCORECARD.md) honest self-assessment.
- CI runs starter and standard-library example test suites.
