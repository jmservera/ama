# Plan issue-2770-live
1. Port the alert-context patch (server.py chat_alert_rows, chat_isolation alerts, chat_panel allowlist) with two tests.
2. Re-run live probes (api, panel, assistant) into docs/reference/research/issue-2770-live-r11-2026-12-06/.
3. Run focused and chat tests, mypy, ruff. Tier FULL (src change); gate left to coordinator.
4. Research note, index, log, commit locally; no push.
