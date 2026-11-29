---
title: Issue 1288 live details
ms.date: 2026-11-29
---

Phase 2: replace the single `self.migrate()` in `Assistants.__init__` with `_migrate_with_backoff`. `MIGRATE_LOCK_DELAYS = (1.0, 2.0, 4.0)`; retry only when `self.mssql` and `is_write_lock_busy(exc)`; on final failure log `exc`, `cause`, `sqlstate` at ERROR and re-raise so `sql` goes False as before. Tests: busy then success, other failure no retry, persistent lock logged without driver text.
