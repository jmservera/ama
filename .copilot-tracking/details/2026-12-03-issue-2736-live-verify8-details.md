---
title: Issue 2736 verify8 details
ms.date: 2026-12-03
---

## Phase 2

Apply the parked read-first change to `Assistants.authorize_user`, `Assistants.registry` and the detail view in `src/core/src/zava_forward/core/assistants.py`, following `listing()`. The registry body moves into a `build(db)` closure run under `_read_connection()` and `rel.read_only()`; it repeats under `transaction()` when a revocation was skipped or a demo admission would be written.

## Phase 3

Tests use the existing assistants test helpers in `src/core/tests/`: count `transaction()` calls for a plain GET (zero), and for the fallbacks (one).

## Phase 4

Run core and api targeted tests sequentially, `ruff check`, and `mypy` in `src/core` (three baseline errors from missing telemetry packages). Write the public note with the per-criterion table.
