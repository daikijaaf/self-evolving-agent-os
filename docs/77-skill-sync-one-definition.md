# Skill-sync: one definition (v1.80.0)

Gap chosen this cycle: `skill_sync_check` (the pre-docs/71 warn
helper) still reimplemented its own looser rule (.py only, docs/
counted as sync) beside the strict `skill_sync_gate`. Two
definitions of the same obligation in one module is the docs/68
failure shape: whichever caller picks the loose one silently
reopens the hole the gate closed. Dialectic (labeled thought
data; premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| The legacy check is harmless because nothing calls it in production | It is exported, tested, and documented (docs/70); the next caller cannot tell which definition is authoritative | fell |
| docs/ counting as sync is a reasonable warn-level rule | That was exactly the 44.7% hole docs/71 closed; a warn that never fires on docs-only sync trains ignoring it | fell |
| Deleting the legacy function is cleanest | External/importing callers would break; delegation keeps the warn-shaped API with one definition | fell |
| Delegating warn == blocked preserves behavior | It changes verdicts by design: 42 historical commits flip ok -> warn; that is the correction, stated not hidden | survived as correction |
| Filename-only backtest understates divergence | The gate also checks net-new skill content when a diff is supplied (docs/74); filename-only is the conservative comparison | survived |

Competition: A delete legacy check; B leave both, document
strict one as authoritative; C delegate legacy check to the
gate. C won: A breaks API for no proof gain, B keeps two
definitions, C is mechanical and testable.

## Change (modules/evolution_kernel.py)

`skill_sync_check(changed, message="", skill_diff=None)` now
delegates to `skill_sync_gate`; `warn` is exactly
`status == "blocked"`, `skill_doc_files` counts skills/ and
SKILL.md only (docs/ no longer counts), and `status` is exposed.

## Backtest (all history, anonymized aggregates only)

111 commits on HEAD, filename-only comparison (conservative,
no net-new diff check): legacy warn 14, strict gate blocked
56, both 14, neither 55, divergent 42. After the change the
legacy check agrees with the gate by construction; gate
classifications themselves are unchanged, so the rolling
last-50 accounted rate is not raised by this change and >=90%
is not claimed. Waiver creep remains 0%.

Proof 31 held. Update, not Evolution: gate hygiene only.
