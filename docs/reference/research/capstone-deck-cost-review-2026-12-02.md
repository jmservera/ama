---
title: Capstone deck cost review and Azure recost, 2 December 2026
description: Findings fixed in the capstone deck, the work-hours Azure cost model, per-home context and cost-lowering levers
ms.date: 2026-12-02
ms.topic: reference
---

## Scope and evidence

Owner request of 2 December 2026: drop "not-for-profit" from the title, recost Azure
for a site that is up only in work hours, show cost per home and at double the homes,
and tabulate services with ways to lower the persistent cost.

Evidence used:

* Live read-only `az` query of resource group `ama` on 2 December 2026 (Container Apps,
  Azure SQL, Log Analytics, Container Registry, model deployments). No billing export was
  retrieved, so actual accruals are not verified.
* Azure Retail Prices API (`prices.azure.com/api/retail/prices`), region uksouth, USD,
  retrieved 2 December 2026. Every meter in the 27 November model returned the same rate.
* [Container Apps billing](https://learn.microsoft.com/en-us/azure/container-apps/billing)
  for active and idle rates and the monthly free grants.
* The deck's own figures: 15,600 modelled homes (60,000 x 26%) and the USD 0.44 per home
  inference scenario on S18.

## Findings fixed

| Finding | Where | Fix |
| --- | --- | --- |
| Title and S01/S04 spoken text described Zava as a not-for-profit | S01, S04, runbook | Removed the descriptor; subtitle kept as "Resident benefit, accountable spend". The evidence-labelled stewardship note and the S17 legal note stay. |
| Low case priced 1.25 vCPU/2.5 GiB, but the live apps total 1.75 vCPU/3.5 GiB (api 1/2, agents 0.5/1, resident 0.25/0.5) | Cost model | Low case now 1.75 vCPU/3.5 GiB. |
| High case assumed 4.75 vCPU; live agents maximum is 5 replicas, api 4 | Cost model | High case is now a stress ceiling of 6.25 vCPU/12.5 GiB for 720 h; the owner asked to assume it is never reached. |
| B28 said the cooldown is 3,600 s; live cooldown is 300 s | B28 notes | Corrected. |
| Low case used 198 app hours (176 working hours plus cooldowns) | Cost model | Replaced by the stated 12 h x 5 d window. |
| Deployed gpt-6.2-sol and gpt-5.4-mini are not priced in the model | B28 notes | Stated; AI stays a USD 0-50 allowance. Rates found: gpt-5.4-mini USD 0.75/4.5 per million input/output, gpt-6.2-sol USD 2-4/10. |
| S18 "double the workload" could be read as double the homes | S18 | Clarified in B28 notes: doubling homes keeps USD 0.44 per home and doubles the cohort total to USD 13,746. |
| B28 stated no per-home context and no levers | B28 | Added per-home tiles, service table and levers. |

Not changed: the protected pages S05 (apart from the additive Azure line), S18, B05 and
B25, which keep their original assumptions.

## Recalculation (USD, 30-day month)

Assumption, not measured: 12 hours x 5 days = 60 of 168 hours (35.7%), or 257.14 hours a
month (60 x 30 / 7). Apps bill at the active rate for every window second; idle rates and the
free grants (up to USD 7.56) are not deducted, so the app lines are conservative.

| Line | Low | High | Working |
| --- | --- | --- | --- |
| SQL S3 (100 DTU, never auto-pauses) | 181.44 | 181.44 | 30 x 6.048 |
| Container Registry Premium | 49.998 | 49.998 | 30 x 1.6666 |
| IoT Hub B1 | 10 | 10 | |
| Event Hubs Standard | 21.60 | 21.60 | 720 x 0.03 |
| 9 private endpoints | 64.80 | 64.80 | 9 x 720 x 0.01 |
| 14 private DNS zones | 7 | 7 | 14 x 0.50 |
| Persistent subtotal | 334.838 | 334.838 | |
| Apps | 68.04 | 680.40 | low 1,620,000 vCPU-s x 0.000034 + 3,240,000 GiB-s x 0.000004; high 6.25 vCPU/12.5 GiB x 720 h |
| Jobs | 0.756 | 151.20 | unchanged |
| Blob, logs, retention | 3.332 | 64.72 | unchanged |
| Alerts, security, operations allowances | 58 | 140 | illustrative provisions |
| AI | 0 | 50 | allowance |
| Total | 464.966 | 1,421.158 | 27 November model: 434.348 / 1,257.862 |

Always-on at one replica of each app would be USD 190.51, so scale-to-zero already saves
USD 122.47. Pieces that cannot go down overnight: SQL S3, the registry, storage, Key Vault,
Log Analytics retention, private networking, IoT Hub and Event Hubs.

## Per home (platform only, a lower bound)

The envelope is a demo-scale platform divided over the modelled cohort. It excludes
production redundancy and any larger SQL, and SQL headroom at double the homes is unmeasured.

| Homes | USD/month | Per home per month | Per home per year |
| --- | --- | --- | --- |
| 15,600 (modelled cohort) | 464.966 | 0.0298 | 0.36 |
| 31,200 (double) | 470.298 | 0.0151 | 0.18 |
| 60,000 (whole stock) | 480.142 | 0.0080 | 0.10 |

Fixed costs (the USD 335 persistent subtotal and the apps) do not grow with homes. Only
Blob, log ingestion and retention and the operations allowance scale, adding about USD 5.33
per doubling of the cohort. Inference is separate and variable: USD 0.4406 per home for
twenty assumed tasks (275,360 tokens at an assumed USD 1.60 per million), USD 6,873 for 15,600
homes and USD 13,746 for 31,200. The source does not define the period; if the tasks recur
monthly, inference (about USD 5.29 per home per year) dominates the platform cost. No exchange
rate is applied; works stay in pounds (GBP 6,082 per home).

## Ways to lower the persistent cost

| Lever | Saving (USD/month) | Status | Trade-off |
| --- | --- | --- | --- |
| SQL S3 to S1 | 145.14 | computed | Less DTU headroom; load test first |
| SQL S3 to S2 | 90.69 | computed | As above, smaller step |
| SQL serverless | about 94 | estimate | Pause needs at least 15 minutes idle; resume takes about a minute; first connection can fail; overnight jobs wake it |
| Registry Premium to Standard / Basic | 30 / 45 | computed | Private link and network rules need Premium |
| Remove a private endpoint | 7.20 each | computed | Opens a public path; a security decision |
| Delete IoT Hub and Event Hubs between demos | 31.60 (46 with endpoints) | computed | Rebuild the sensor path before showing |
| Log sampling, shorter retention | under 3 expected, up to 62.80 at high volume | computed | Thins audit and troubleshooting evidence |
| Reserved capacity | none today | not a fit | SQL reservation covers vCore, not DTU; Container Apps spend is small |
| Dev/test pricing | unknown | unassessed | Eligibility not checked |
| Smaller model for non-critical tasks | varies | not priced | Quality; a UK-only model needs repricing |
| Shut the demo environment on a schedule | compute only | not priced | Demo readiness and cold starts |

## Verified and estimated

Verified on 2 December 2026: unit rates (Retail Prices API), live replica limits, sizes,
SQL SKU and cooldown. Estimated: the uptime window, per-home division, serverless saving,
AI allowance, security and operations provisions. Not done: billing actuals, native
PowerPoint export (the PDF is a LibreOffice render), any deployment or configuration change.
