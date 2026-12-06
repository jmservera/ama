---
title: Demo sensors stale (FAIL-1), root cause and evidence
description: Why 0355 and 0030 readings stopped on 2026-12-06 and what the repository now does about it
ms.date: 2026-12-06
---

Source: demo verification report (run 2026-12-06 20:55 to 21:20 UTC), live Azure read-only queries in resource group `ama` on 2026-12-06 23:40 to 23:50 UTC. Synthetic data only; no credential or certificate content is recorded here.

## Finding

The simulator did not stop. `job-live-simulator` ran every slot and reported Succeeded, but since about 06:00 UTC on 2026-12-06 every send was refused by IoT Hub (`Connection Refused: not authorised`, MQTT result code 5). The 288 per-home device X.509 certificates were issued on 2026-11-21 and 2026-11-22 with a 14 day life and expired on 2026-12-05 23:08, 2026-12-06 05:24 and 2026-12-06 06:18 UTC. The 05:24 group holds home 0355 (last reading 05:15Z). The receiver, running normally, had nothing to receive.

Three repository defects hid this:

* `_report` passed a dict to the logger; the diagnostic redaction replaced it with `<withheld>`, so the console log never showed the failure code.
* The simulator retried every refused device three more times (about 780 retries a slot, 3 minute runs) instead of naming the expired certificate once.
* The deployed image (build `e314d2f7d`) predates #2907 (exit 5 when nothing is delivered), so the failed-execution alert never fired.

## Change

`src/api/src/zava_forward/api/live_simulator.py`: an expired certificate is refused before connecting with the non-retryable code `DEVICE_CERT_EXPIRED`; slot summaries log `codes=DEVICE-CERT-EXPIRED=N`. Regression tests: `ExpiredCertificateTests` in `src/api/tests/test_live_simulator.py`. Runbook: `infra/monitoring-runbooks.md`, section Job live simulator.

## Criteria

| Criterion | Status | Evidence |
| --- | --- | --- |
| Find why readings stop | Proven | Log slot lines `sent=0 failed=~257` since about 06:00 UTC; code 5 not authorised; certificate `notAfter` dates; no estate change in the activity log |
| Code defect fixed or watchdog added, with regression test | Proven | Commit in this branch; red before (4 errors), green after |
| Failure cause visible in logs | Proven in tests; live unproven | `test_failure_codes_survive_diagnostic_redaction`; needs a rebuilt image |
| Failed-execution alert fires when nothing is delivered | Source proven (#2907 exit 5, test exists); live unproven | Deployed image predates #2907 |
| Reading under 900 s old for 0355 and 0030 on the live demo | Unproven | Needs certificate reissue and registration outside this repository (external CA tool, hub device registry, job secrets) and an image rebuild; ACR is firewalled to this client. Owner action listed below |

Owner actions before 2026-12-14 09:00 UTC: reissue and register device certificates valid past 14 December, update the simulator job secrets, rebuild and deploy the simulator image from this commit, then confirm `sent` above 0 for one slot and 0355 and 0030 fresher than 900 s. Certificates issued today with a 14 day life last to 20 December.
