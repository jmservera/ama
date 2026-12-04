# Details: issue 2600 live (2026-12-01)

## Phase 2

* `src/core/src/zava_forward/core/continuity.py` `continuity_publish`: `late` = source ai and (epoch not current, or an active suspension exists and the demo owner override is not in force).
* Test: override in force and an open all-scope suspension, result not late; same store without the override, late; override in force but epoch changed, still late.

## Phase 3

* `docs/reference/research/issue-2600-live-provisioning-2026-12-01.md`, `README.md` index, `log.md`, `docs/capstone/demo/runbook.md` note.

## Tier

FULL classification (src change). Targeted checks only; no `--all`.
