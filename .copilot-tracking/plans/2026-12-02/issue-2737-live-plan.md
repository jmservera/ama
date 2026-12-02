# Issue 2737 plan (2026-12-02)

Tier: FULL (src code changes); `rpi-checks.py --all` is not run by the worker.

* [ ] Phase 1: constants and ledger bounds (`MAX_THREAD_TURNS` 100, `CALLS_PER_REQUEST` 6, `AGENT_DEPTH` 2, `MAX_SUB_AGENTS` 3; chat authority `max_calls`/`max_depth`).
* [ ] Phase 2: router `agents` list for multi-match questions.
* [ ] Phase 3: chat fan-out, one span and one call (plus optional repair) per sub-agent, merged sections.
* [ ] Phase 4: demo meter seeds the remaining assistant capabilities; fixes the `authority-unknown` holds.
* [ ] Phase 5: web copy for depth; regression tests (router, panel fan-out and caps, meter, UI limits text); update existing tests.
* [ ] Phase 6: targeted tests, mypy, ruff; research note; commit.

Details: [details](../../details/2026-12-02/issue-2737-live-details.md).
