---
title: Issue 2202 live details (2026-11-29 pass)
---

Phase 2 detail: reuse `is_write_lock_busy`; retry only the audit event; re-raise otherwise. Do not change `_retry_lock_busy` semantics. Phase 3 detail: patch `audit` on the store to raise the driver-style lock error once after commit, using the helper pattern near `lock_busy_saves` in `test_chat_panel.py`.
