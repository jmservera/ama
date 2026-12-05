# Changes (2026-12-04)
Files: src/core/src/zava_forward/core/chat_case_answers.py (safety intent gains `questions?`), src/core/tests/test_chat_case_answers.py (one case), docs/reference/research/2026-12-04-issue-2736-live-r346.md and folder, docs/reference/README.md, docs/reference/log.md.
Tier: FULL (src change). Local validation: 18 + 179 core chat tests pass, ruff ok, mypy 3 pre-existing environmental errors in untouched files. rpi-checks --all not run (coordinator). Not deployed.
Witness note: implement-start reported source dirty (parallel edit call raced the witness).

| Criterion | Status |
| --- | --- |
| Reproduce withheld safety question | Proven (abstain on 0148, 0331, 0741 on 0000346) |
| Determine cause | Proven (intent regex lacks `questions`) |
| Fix without weakening gates | Proven locally |
| Regression tests | Proven |
| Telemetry works | Proven in r345 note; not re-queried; no telemetry change |
| Live answers on held case | Partly: 0122, 0150, 0151 answer; 0148, 0331, 0741 abstain until deploy |
| Model answer clears gates live | Proven (0122, 0150, 0151) |
| Fix live after deploy | Unproven (not deployed) |
