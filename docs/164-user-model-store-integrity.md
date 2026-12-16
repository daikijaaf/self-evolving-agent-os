# User-model-store integrity (v1.166.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: owner-correction protection and input-shape
validity in modules/user_model_store.py, the SQLite persistence
layer for user_model (parent hardened docs/161; the store itself
had no dedicated integrity doc). Inventory units added: 0 (no
third-party application observed; records are not inventory).
Owner minutes: 0 requested, no queue addition.
Degrees held: soul 81, vessel 90, proof 31. Detached gate
hardening, not phase progress (docs/87/88). Update, not
Evolution: no unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 3 rounds under the unified chain; Muse fetched,
probed, verified each spec by executing it, implemented and
tested. Round-1 spec named API shapes that do not exist
(associations user argument, window "30d", _get_observation) and
chose str() coercion for source/note; round-2 required non-empty
rationale, breaking the rationale="" default, and claimed link
cycles loop infinitely (the _user seen-set guard prevents that).
Round-3 confirmed the corrections below.

## Measured before

- Owner protection depended on spelling: observe(source="system"),
  then observe(source="Owner", value="owner_fix", confidence=1.0)
  stored source='Owner' because _row_tuple did not canonicalize
  source while the SQL guard compares exact 'owner'; a later
  system observe overwrote the owner fix. user_model.observe
  already canonicalizes source (docs/161); the store was a looser
  copy. observe(source=123) and observe(note=123) were stored;
  note=None and rationale=None raised raw sqlite IntegrityError.
- state/effective/associations with now=NaN or now=-inf read zero
  age (max(0.0, now-ts)), so stated confidence never decayed;
  now="x" raised raw TypeError; associations(now=NaN) returned
  stated pairs at full confidence.
- propose_attribute accepted support=True, -5, 2.9 and "99"
  (int() coercion stored 99); evolve_registry(
  auto_activate_support=-1) activated every proposal, while "no"
  and NaN silently activated none; generate_candidates(
  min_support=True) and min_support=0 were accepted.
- add_traces_batch whys="abc" stored per-character WHY tokens
  ['a','b','c'].
- associations(window="bogus") returned [] (measured-empty)
  while state() raises for unknown window; limit=-1 silently
  dropped results, limit=0 returned all, limit=True accepted.
- merge_attribute("price_03","Price-03") self-merged;
  link_identity("U9","u9") self-linked; 2-cycles accepted and
  resolved to an entry-point-dependent member.
- ingest_batch(dict) and ingest_batch("abc") raised raw
  TypeError; tuple and generator rows worked and still do.

## Premise attack

- Premise: owner-correction protection is spelling-invariant.
  Counterexample measured above. Fate: fallen; source
  canonicalizes through the parent _canon before storage.
- Premise: coercing non-string source/note is tolerant and safe.
  Counterexample: str(None)="none" and str(True)="true"
  manufacture sources; parent precedent raises. Fate: fallen;
  non-string source/note/rationale raise ValueError, "" stays
  valid where it is the default.
- Premise: temporal parameters are validated before use.
  Counterexample: now=NaN immortal confidence. Fate: fallen;
  one finite non-bool guard for state/effective/associations.
- Premise: support thresholds are validated integers.
  Counterexample: support="99", auto_activate_support=-1.
  Fate: fallen; non-bool int in range or ValueError.
- Premise: sequence parameters are validated as sequences.
  Counterexample: whys="abc" per-character. Fate: fallen for
  whys and ingest rows; tuple/generator normal shapes survive.
- Premise: self-reference and cycles are rejected.
  Counterexample: respelled self-merge/self-link, 2-cycle.
  Fate: fallen; canonical comparison, cycle refusal. A cycle
  makes identity resolution arbitrary (which member _user lands
  on depends on entry point), so the store refuses creating one;
  parent user_model.link_identity does not refuse, a deliberate
  divergence.
- Premise: resource parameters are bounded. calibrate(
  bins=10**7) completes but allocates 10^7 buckets. Fate:
  undecided; no bound set without deployment context.
- Premise: hardening this store raises proof or inventory.
  Fate: fallen; proof 31 held, inventory 0, detached.

## Competition

Candidate fixes: (1) SQL-side LOWER() comparison for source,
(2) refuse non-canonical source, (3) canonicalize in _row_tuple
reusing parent _canon. (1) fell: dialect dependency, does not
fix non-string source. (2) fell: breaks mixed-case callers the
parent accepts. (3) won: single enforcement point, SQL exact
guard becomes sound. For counts/limit/now, clamp/coerce fell to
raise: silent correction manufactures measurements. For batch
shapes, require-list fell to iterable-of-dicts: tuple/generator
rows are measured normal shapes. Alternative gaps deferred:
thought_ledger label_state read-path (docs/162 residual, write
path fixed), proxy_labels bool ids (docs/163 residual).

## Change

_row_tuple: source=_canon(...), note must be str.
propose_attribute: rationale str, support non-bool int >= 0.
generate_candidates min_support int >= 1; evolve_registry
auto_activate_support None or int >= 0. Shared _valid_now for
state/effective/associations. associations validates window
against WINDOWS and limit positive int or None.
add_traces_batch refuses str/bytes/non-iterable whys.
merge_attribute refuses canonical self-merge; link_identity
refuses canonical self-link and cycle-closing links.
ingest_batch refuses str/bytes/dict/non-iterable and non-dict
rows with ValueError; tuple/generator rows unchanged.

## Residual, undecided

- why_patterns min_support validation (silent [] for "x" today;
  parent UserIntelligence.patterns raises) and
  generate_candidates limit validation (limit=-1 returns [],
  limit=True creates one candidate) — named residuals.
- calibrate bins resource bound undecided.
- thought_ledger label_state read-path and proxy_labels bool
  ids remain open residuals from docs/162/163.
- Value shapes in observe (value=True stated) not decided here.
- Competition idea (not run): adversarial Unicode fuzz harness
  generating respelling variants across gate modules.

## Backtest

Labeled thought data is the measured shape table above; no
private data, anonymized aggregates only. Full suites after the
change: modules/tests 631 tests OK (8 new), starter/tests 305
tests OK (working tree includes untracked modules/somatic.py
work not in this commit). Falsifier: an owner row arriving as
"Owner" being system-overwritten, now=NaN stating, support="99"
or auto_activate_support=-1 being accepted, whys="abc" storing
per-character tokens, associations(window="bogus") returning [],
or a respelled self-merge/self-link succeeding means rollback;
none did after the change.
