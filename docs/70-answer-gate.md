# Answer gate: skills, stale docs, provenance, critic

Source pattern: Anthropic's internal data agent (public blog
infographic). Their measured numbers, not ours: 95% of data
questions automated, ~95% accurate with skills vs <=21% same model
without, one month of stale docs drops accuracy 95 -> 65, critic
subagent +6% accuracy at +72% latency, ~90% of data PRs update a
skill, correction loop proposes one-line doc fixes for owner
approval.

## Mapping to this OS

| Their element | Here | State |
|---|---|---|
| Red flags (PII/restricted) stop, route to owning team | action envelope + owner queue | existed; now also answer gate |
| Clarify period/segment/why | premise/preflight | existed as prose; now checked fields |
| Dashboard exists? send it | reuse before recompute | gap; now gate route |
| Skills in markdown (knowledge/runbook/rules) | 151 skills, 75 docs | existed; accuracy contribution unmeasured |
| Source-of-truth ranking | credibility/provenance | existed; ranking now explicit |
| Critic subagent breaks the draft | supervisor/competition, different family | existed; independence now checked, latency priced |
| Every answer shows source + owner | provenance lists | gap at answer level; now blocked without both |
| PR hook: skill updated too? | docs sync 38/38 code commits (last 50), skill sync 17/38 = 44.7% | measured; below their ~90% |
| Correction loop, owner approves | corrections ledger, owner stops | existed; proposal-only item added |
| Stale docs decay | freshness decay in credibility | existed for data; doc-age claim cap added |

## Implemented (modules/evolution_kernel.py, no new module)

- `answer_gate`: stop_owner on red flags -> clarify missing
  period/segment/why -> existing_artifact -> blocked without
  provenance source+owner -> answer with ranked sources,
  accuracy cap, critic independence flag.
- `stale_doc_cap`: 0.95 fresh -> 0.65 at 30 days, flat beyond
  (unmeasured shape not claimed); unknown age -> no claim (None).
- `skill_sync_check`: code change without skills/docs change warns.
- `correction_item`: wrong-answer report -> pending_owner proposal,
  never auto-applied.

## Honest limits

- Their 95/21/65 numbers do not transfer. Our skill contribution
  to accuracy is unmeasured; extractor recall on human gold is
  0/48, so no accuracy claim is made here. The cap only lowers
  claims, it never raises them.
- Repo is days old: 0 of 226 skill/doc files are >7 days by mtime,
  so stale decay is untested in the field.
- Gate is a pure function, not yet wired into the hourly cycles;
  wiring needs a before/after measure, not assertion.
- Proof 31 held. This is an Update, not Evolution.
