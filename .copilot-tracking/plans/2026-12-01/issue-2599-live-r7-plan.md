# Plan r7

Refs #2599. Tier FULL.

* [ ] P1 `projection.out_of_scope_values` plus `withheld_scope_values(..., out_of_scope=None)`; substring test on joined visible text.
* [ ] P2 `Assistants._view`: memoise the index per listing; span-only stages `listing.views.{authorize,snapshot,sensors,visibility,guard}`; extend `telemetry.StageName`.
* [ ] P3 Tests in `src/api/tests/test_quality_sensors.py`: scan-count bound, equivalence against the old algorithm; telemetry stage names.
* [ ] P4 Research note and evidence folder under `docs/reference/research/`, index and log.
* [ ] P5 Targeted tests, ruff, mypy; commit.
