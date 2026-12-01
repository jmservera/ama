# Plan r2: issue 2599 (Refs #2599)

Tier FULL (src change). Coordinator runs the gate; `rpi-checks.py --all` is not run. No Azure change, no deploy.

* [x] Phase 1: live measurement and root cause (research r2).
* [x] Phase 2: critique once (critique r2), revised design.
* [ ] Phase 3: `listing()` reads on `_read_connection()` under `rel.read_only()`, repeating under the write transaction only when a revocation was skipped; `rai_metrics()` reads lock-free. Tests in src/api/tests/test_assistants.py.
* [ ] Phase 4: research note in docs/reference/research, README index, log; changes record with per-criterion table.
* [ ] Phase 5: review once, commit locally.
