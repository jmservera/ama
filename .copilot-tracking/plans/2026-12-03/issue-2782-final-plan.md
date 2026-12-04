---
title: Issue 2782 final plan
ms.date: 2026-12-03
---

Refs #2782. Tier: focused (scripts, docs only; no `src` change).

1. [x] Research live FAILs (research note).
2. [x] Critique once; amendments applied.
3. [ ] `reset_demo_baseline.py`: default the cohort to the 20 homes in `demo-baseline.md` when `--cohort-file` is absent; extend `test_reset_demo_baseline.py`; update `scripts/demo/README.md`.
4. [ ] Document `ZF_BUILD_COMMIT` (`tools/build_demo_images.py` or `--build-arg`) in the demo image recipe docs (`src/api/README.md`, `scripts/demo/README.md`).
5. [ ] Run `scripts/demo` tests, ruff, then the live cycle: check, reset dry run, apply, check; save evidence.
6. [ ] Write `docs/capstone/demo/baseline-cycle-2026-12-03.md`, research note, index and log entries.
7. [ ] Review once, commit.
