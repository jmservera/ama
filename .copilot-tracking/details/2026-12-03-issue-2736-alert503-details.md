---
title: Issue 2736 alert 503 details
ms.date: 2026-12-03
---

## Phase 1

In `src/core/src/zava_forward/core/rule_engine.py`, `_schema_current()` reads `sys.tables` (name, `ledger_type_desc`) and, without ledger, `sys.triggers`. It returns true only when all of `TABLES` exist and each is an append-only ledger table, or has its `{table}_append_only` trigger. `__init__` returns early when `dialect == "mssql"` and the check is true; otherwise the existing locked DDL runs unchanged.

## Phase 2

New test file `src/core/tests/test_rule_engine_schema_current.py` using a stub law with `dialect="mssql"`: current schema (ledger and trigger forms) opens no transaction; missing table, wrong ledger kind and missing trigger open the transaction; a failing read propagates.

## Phase 3

`python3 -m unittest` for the new file plus `test_regulatory_chat` and rule-engine tests; `python3 -m mypy` and `ruff check` and `ruff format --check --isolated --line-length 100` in `src/core`.

## Phase 4

Changes record with per-criterion table; review once.
