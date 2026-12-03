---
title: Issue 2782 final review
ms.date: 2026-12-03
---

Review executed once on the working tree diff. Outcome: conformant with routed follow-ups; no material finding open.

* Script change is small, allowlist and write paths unchanged; the granted count now matches the check. Tests pass (24).
* Evidence files carry ids, counts and states only; secret scan found nothing.
* Unproven items are stated as unproven in the report and changes record.

Routed follow-ups (later user-selected work):

1. Receiver retry with back-off for `SENSOR_WRITE_LOCK_BUSY` and Event Hub connect faults inside its window (needs image build and job update).
2. Rebuild and roll the API image with `ZF_BUILD_COMMIT`; pin `job-live-simulator` by digest.
3. Read-only consent expiry route so the check stops reporting BLOCKED.
