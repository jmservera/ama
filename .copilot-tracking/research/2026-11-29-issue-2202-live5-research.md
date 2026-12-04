---
title: Issue 2202 live research (2026-11-29 pass)
---

Refs #2202. Research disposition: executed. Planning Readiness: Ready. Evidence: [raw output](../../docs/reference/research/issue-2202-live-20261129T124500Z/) (az state, probes, screenshots, API log window).

Findings: API `--0000195` (then `--0000196` and `--0000197`, rolled by other workers during the pass), resident `--0000036` and agents `--0000007` run with `ZF_CONTAINER_HARDENING=enforced` on three apps and five demo jobs. Sensor GETs 30 of 30 returned 200, chart and gauges render, consent checkbox shows, six questions route, coverage is 58.9% (261 of 443 homes). Image digest to commit provenance is unreadable (ACR public access Disabled, every ACR task run Failed or empty).

Defect: under the receiver's write lock one chat ask returned 400 "Output attribution is immutable." (retry then 200). Log: "Chat answer save waited for the SQL write lock; retry 1" at 12:53:46 on the same ask. Cause in source: `chat_add_message` commits the message and its metered ledger output, then writes the audit event `_chat_event` outside the transaction. A lock timeout there escapes after the commit, `_retry_lock_busy("answer", save_answer)` repeats the whole save, the second attempt takes seq+1, and the ledger refuses a second output for the same root. Without metering the same repeat would store a duplicate message (also for the question save). `chat_create_thread` already retries only its post-commit event.

Planning direction: retry the post-commit event inside `chat_add_message` (bounded, lock-busy only) so the outer save never repeats a committed write; regression test; core and API tests, ruff, mypy. Full tier (src change); no deployment (not authorised for rebuild in this brief beyond reading).
