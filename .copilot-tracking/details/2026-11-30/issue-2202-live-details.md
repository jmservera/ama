# Phase details: issue 2202 live proof (2026-11-30)

* Phase 1: tools/demo_preflight.py, probe_*.py copied from the 29 November evidence dir; read-only az and Playwright; credentials read at run time.
* Phase 2: COMMIT_TAG regex in tools/demo_preflight.py; extend tools/test_demo_preflight.py. Run `python3 -m unittest tools.test_demo_preflight`, ruff check and ruff format --isolated --line-length 100 --check.
* Phase 3: docs/reference/research/issue-2202-live-2026-11-30.md, README index paragraph, log.md entry.
* Phase 4: changes and review records under .copilot-tracking, witness boundaries, commit with Refs #2202 and trailers.
