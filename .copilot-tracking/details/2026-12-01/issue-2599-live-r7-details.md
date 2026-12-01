# Details r7

* P1 Files: `src/core/src/zava_forward/core/projection.py`. Public signature gains an optional fourth argument; every existing caller is unchanged.
* P2 Files: `assistants.py`, `telemetry.py`. Stages wrap work only; no attributes.
* P3 Files: `src/api/tests/test_quality_sensors.py`, existing `test_telemetry.py` stage test if present.
* P4 Files: `docs/reference/research/issue-2599-realistic-profile-2026-12-01.md`, `docs/reference/research/issue-2599-realistic-profile-2026-12-01/`, `docs/reference/README.md`, `docs/reference/log.md`.
* Validation: api `test_quality_sensors`, `test_assistants`, core `test_telemetry`, `test_projection*`; ruff; mypy in `src/core` and `src/api`.
