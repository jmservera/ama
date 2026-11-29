---
title: Issue 146 details, run 20261129T195740Z
ms.date: 2026-11-29
---

1. server.py `do_GET`: handle `/livez` before the `/healthz` branch; no store access.
2. containerapps.bicep line 265: liveness path `/livez`.
3. Tests: infra `test_container_contract.py`, `test_container_hosting_completeness.py`, `test_bicep_policy.py` expectations; api `test_livez_ignores_database_state`.
4. Run infra container tests, api server tests, mypy in `src/api`, ruff.
