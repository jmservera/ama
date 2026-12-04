# Demo baseline reset report

Run: 20261203T142128Z; mode: apply. Case ids only; synthetic data.

## Baseline

| Entity | Field | Required value | Demo beat |
| --- | --- | --- | --- |
| ZF-2025-0031 | checklist EPC, Survey | present | queue then pre-opened case |
| ZF-2025-0031 | checklist Design, Consent | missing | gap check abstains or lists both |
| ZF-2025-0031 | owner and waiting on | Aadi Kapoor | accountable owner and next action |
| ZF-2025-0031 | handoff | Offered to Miguel Garcia, unconfirmed, overdue at demo date | overdue handoff |
| ZF-2025-0031 | unreviewed AI proposals | 0 | no AI suggestions before the live run |
| ZF-2025-0029 | unreviewed AI proposals | 0 | resident own-record beat |
| ZF-2025-0029 | sensor sharing choice | not granted | resident ticks the choice live |
| ZF-2025-0030 | sensor readings | fresh | fresh sensor home |
| ZF-2025-0355 | sensor readings | fresh | quality telemetry beat |
| sensor cohort | consent mix | 10 granted, 10 declined | map filter |
| sensor cohort | consent expiry | after demo date (target 2026-12-21) | demo window |

## Findings before

| Case | Field | Expected | Observed | Status | Next step |
| --- | --- | --- | --- | --- | --- |
| ZF-2025-0029 | unreviewed AI proposals | 0 | 0 | ok | - |
| ZF-2025-0031 | unreviewed AI proposals | 0 | 0 | ok | - |
| ZF-2025-0031 | checklist EPC, Survey | present | as expected | ok | - |
| ZF-2025-0031 | checklist Design, Consent | missing | as expected | ok | - |
| ZF-2025-0031 | owner and waiting on | Aadi Kapoor | owner Aadi Kapoor; waiting on Aadi Kapoor | ok | - |
| ZF-2025-0031 | handoff | Offered to Miguel Garcia, unconfirmed, due before 2026-12-14 | Offered to Miguel Garcia, due 2026-10-16T08:00+00:00 | ok | - |
| ZF-2025-0029 | sensor sharing choice | not granted | not granted | ok | - |
| ZF-2025-0030 | sensor readings | fresh | ok/stale | manual | check job-live-simulator and job-live-receiver executions; do not change their schedule from here |
| ZF-2025-0355 | sensor readings | fresh | ok/stale | manual | check job-live-simulator and job-live-receiver executions; do not change their schedule from here |
| sensor cohort | consent mix | 10 granted, 10 declined | 10 granted, 10 withheld | ok | - |
| sensor cohort | consent expiry | after 2026-12-14 | not read (control expiry is in SQL) | manual | tools/demo_consent_mix.py apply with --window-days so the window ends on or after 2026-12-21 |

## Actions

* none

## Findings after

| Case | Field | Expected | Observed | Status | Next step |
| --- | --- | --- | --- | --- | --- |
| ZF-2025-0029 | unreviewed AI proposals | 0 | 0 | ok | - |
| ZF-2025-0031 | unreviewed AI proposals | 0 | 0 | ok | - |
| ZF-2025-0031 | checklist EPC, Survey | present | as expected | ok | - |
| ZF-2025-0031 | checklist Design, Consent | missing | as expected | ok | - |
| ZF-2025-0031 | owner and waiting on | Aadi Kapoor | owner Aadi Kapoor; waiting on Aadi Kapoor | ok | - |
| ZF-2025-0031 | handoff | Offered to Miguel Garcia, unconfirmed, due before 2026-12-14 | Offered to Miguel Garcia, due 2026-10-16T08:00+00:00 | ok | - |
| ZF-2025-0029 | sensor sharing choice | not granted | not granted | ok | - |
| ZF-2025-0030 | sensor readings | fresh | ok/stale | manual | check job-live-simulator and job-live-receiver executions; do not change their schedule from here |
| ZF-2025-0355 | sensor readings | fresh | ok/stale | manual | check job-live-simulator and job-live-receiver executions; do not change their schedule from here |
| sensor cohort | consent mix | 10 granted, 10 declined | 10 granted, 10 withheld | ok | - |
| sensor cohort | consent expiry | after 2026-12-14 | not read (control expiry is in SQL) | manual | tools/demo_consent_mix.py apply with --window-days so the window ends on or after 2026-12-21 |

Read model refresh: refreshed.

* Counts and ids only; no names, documents or tokens are recorded.
