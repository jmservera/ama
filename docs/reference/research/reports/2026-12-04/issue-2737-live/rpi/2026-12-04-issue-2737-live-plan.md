# Plan 2026-12-04: issue 2737 live

* [x] Phase 1 research and live probe (multi-agent, 0122 withhold reproduced 2 of 4)
* [ ] Phase 2 fix: in src/core chat_panel.py, a multi-agent turn where no consulted agent gave a usable answer is routed to the case-rules fallback (`ungrounded`) instead of a bare contract withhold; sub-agent names still listed
* [ ] Phase 3 tests: update the empty-answers test; add all-invalid-agents test; run api and core chat_panel tests, ruff, mypy
* [ ] Phase 4 live: model-backed multi-turn thread on current revision; record unproven items
* [ ] Phase 5 evidence note, changes record with per-criterion table, KB index/log, archive RPI copies, commit

Tier: FULL (src change); the coordinator runs rpi-checks.py --all, not this worker.
