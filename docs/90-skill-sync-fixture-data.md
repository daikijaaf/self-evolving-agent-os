# Skill-sync: fixture data is code (v1.93.0)

Gap chosen this cycle: fixture HTML has been code since
docs/86 and fixture JS since docs/73, but fixture data in
other formats staged as no_code. Measured: 14 files under a
fixtures/ segment; 6 HTML and 1 JS already gated, 7 XML feed
fixtures and 1 JSON fixture not gated. The snapshot tests
copy fixtures/ into a temp project root and assert workbook
rows, connections, models and second-run idempotency against
them, so emptying or simplifying a feed changes what the
tests prove without any skill sync or waiver: the docs/81/83
proof-input hole in XML/JSON form. Verified before the
change: a fixture XML or JSON alone returned no_code.

Dialectic (labeled thought data; premise / counterargument /
fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Fixture data is data, not behavior | Snapshot tests assert rows and idempotency against these exact feeds; weakening a feed weakens the proof, as with fixture HTML (docs/86) | fell |
| All XML/JSON is therefore code | 208 JSON files, mostly results outputs; gating regeneration manufactures waiver creep (docs/82) | fell |
| Scope to examples/ only | Every measured fixture is under examples/, but the class is defined by the fixtures/ segment, not the lab location; a starter fixture would be the same hole | fell |
| Every fixture extension is the same class | Only XML/JSON measured under fixtures/; csv/txt fixtures do not exist in this repo | undecided, not built |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73-86) | undecided, not built |

Competition: A leave as data (silent fixture weakening
stays); B extension-wide XML/JSON (results gated, waiver
creep); C XML/JSON under a fixtures/ segment only (8
measured proof inputs gated, outputs untouched). C won.
This is gate hardening, a detached accumulation under
docs/87/88: it closes a proof hole but does not count as
phase-one progress, and proof 31 is unchanged.

## Change

`modules/evolution_kernel.py`: `_is_code_file` returns True
for `.xml`/`.json` under a `fixtures/` segment. Test: new
`test_skill_sync_fixture_data_is_code`.

## Backtest (all history, anonymized aggregates only)

124 commits on HEAD before this change, filename-only
(conservative): synced 38, blocked 56, no_code 30, waived 0,
identical before and after; zero reclassified (the 2 commits
touching fixture XML/JSON also changed code and skills).
Waiver creep 0%. Rolling last-50 accounted rate is measured
after this commit by the gate CLI; >=90% is not claimed
until measured. Proof 31 held; degrees unchanged. No
consultation with another AI this cycle.
