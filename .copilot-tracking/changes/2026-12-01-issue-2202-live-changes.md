# Changes: issue 2202 (2026-12-01)

* tools/demo_preflight.py: revisions listed with --all; row names the rollback target (newest inactive revision).
* tools/test_demo_preflight.py: regression test (13 tests pass; ruff check and format clean).
* docs/reference/research/issue-2202-live-2026-12-01.md, evidence folder, README index, log entry.
Tier: focused (tools only, no src change). Live read-only preflight run recorded.

| Criterion | Status |
| --- | --- |
| Revisions Running and Healthy | Proven (API --0000279, resident --0000040) |
| Hardening enforced with rollback noted | Enforced proven; rollback target recorded live (--0000278, --0000039); not exercised (no drills) |
| Agents app difference explained | Proven earlier (no ingress, queue worker) |
| Owner demo checks (charts, gauges, consent, chat, half homes) | Unproven today; proven 2026-11-30; readings stale while simulator job fails |
