# Issue 2619 plan

* [x] Phase 1: validator accepts bounded optional trace_context (core ai_consumption.py) with tests in test_ai_consumption.py.
* [x] Phase 2: carry allowlisted hold reason: agents chat.py sets `reason` on ModelUnavailable; core chat_panel.py shows it in the spend-held fallback and note; tests.
* [x] Phase 3: run core, agents, api chat tests, mypy and ruff; build and deploy the api image by the documented route; verify live with one chat question; delete the throwaway job.
* [x] Phase 4: research note under docs/reference/research, changes record with per-criterion table, review, commit.

Tier: FULL classification (src change); the full rpi-checks gate is run by the coordinator, not here.
