# Changes issue-2770-live
Source changes: server.py (chat_alert_rows, wired to ChatIsolation.alerts), chat_isolation.py (ALERT_LIMIT, _alert_rows, _alert_facts), chat_panel.py (allowlist), tests test_chat_isolation.py and test_rule_alerts.py. Ported from sibling commit cda386a00a; unrelated ai_tasks files reverted. Note: the port was staged before this record was persisted. Docs: research note r11, index, log.
Validation: test_chat_isolation + test_rule_alerts 44 OK; core test_chat* 266 OK; api test_chat* 173 OK (1 skipped); api mypy clean; ruff clean; core mypy 3 pre-existing env errors. Tier FULL; complete gate not run (coordinator).

| Criterion | Status | Evidence or reason |
| --- | --- | --- |
| C1 alerts visible for homes | Proven live | api-probe.json, panel on ZF-2025-0031 |
| C2 synthetic and labelled | Proven live | synthetic-demo label in panel |
| C3 AI alert help demonstrable | Unproven | RegulatoryChat 403 (tenant role, out of scope); live image lacks fix, deploy is a production change; local tests only |
| C4 plain panel, no checkbox | Proven live | 0 checkboxes, screenshot |
| C5 existing behaviour intact | Proven locally | chat/isolation/alert suites; live telemetry not re-probed |
