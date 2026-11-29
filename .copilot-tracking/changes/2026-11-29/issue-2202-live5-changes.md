---
title: Issue 2202 live changes (2026-11-29 pass)
---

Refs #2202. Status: implementation starting. Planned: `src/core/src/zava_forward/core/chatthreads.py` (`chat_add_message` post-commit event retry), `src/core/tests/test_chat_panel.py` (regression), research note and log entry. Final per-criterion table is added at the end of this record.

## Changes made

* `src/core/src/zava_forward/core/chatthreads.py`: `chat_add_message` retries its post-commit `chat.message.added` audit event on a write-lock timeout (two repeats, lock-busy only), so the caller's `_retry_lock_busy` never repeats a committed save (live 400 "Output attribution is immutable", or a duplicate message without metering).
* `src/core/tests/test_chatthreads.py`: regression test (fails without the change, verified by stashing the fix).
* `docs/reference/research/issue-2202-live-2026-11-29.md`, evidence dir `issue-2202-live-20261129T124500Z/`, `docs/reference/README.md` and `docs/reference/log.md`.

Validation (tier FULL by src change; no `rpi-checks.py --all`): core chat tests 170 OK, API chat tests 558 OK (1 skipped), ruff check clean, mypy 3 pre-existing errors in untouched files. Hosted CI not observed (nothing pushed). Not deployed.

## Per-criterion table

| Criterion | Status | Basis |
| --- | --- | --- |
| Images rebuilt from main and rolled | Partly proven | All run; digest to commit provenance unreadable (ACR firewall, task runs Failed) |
| Revisions Running and Healthy | Proven | az-state.txt |
| ZF_CONTAINER_HARDENING enforced, rollback noted, agents difference explained | Proven; rollback noted not exercised | enforced on 3 apps and 5 jobs; agents idle by design; no drills authorised |
| Sensor charts, map gauges, consent checkbox, chat routing, half of homes | Proven | probes and 58.9% coverage; one chat 400 fixed in source, not deployed |
| Live receipt and log entry | Proven | research note and log entry |
| Unproven | Provenance, rollback drill, live effect of the fix | registry firewall, not authorised, needs rebuild |
