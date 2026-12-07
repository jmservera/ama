---
title: Capstone demo baseline specification
description: Single-source list of the entities, fields and values the synthetic capstone demo must hold on the panel date, with the demo beat each value serves and the current live drift
ms.date: 2026-12-04
---

Refs #2781. Scope is the synthetic desktop demo for the panel on Mon 14 Dec 2026 10:30 CET (09:30 UTC). All people, homes and readings are fictional. Owner decisions of 2026-11-18 apply: live Azure is authorised in resource group `ama`, with no drills, no Key Vault rotation and no production change.

This page is a specification, not a reset. It states the required value for each field and how to read it back. A reset must follow the rules in [Reset rules](#reset-rules). The evidence behind each value, and the proven or unproven status of each acceptance criterion, is in the [2781 research note](../../reference/research/issue-2781-live-2026-12-03.md).

## How to read this page

* Demo date `D` is 2026-12-14. Option (b) for time-dependent values: seed dates relative to `D`, never to the day the seed runs. Each time rule below states its offset.
* The generator is `tools/synthetic-data/retrofit-flow/zava-forward-year-one/generator/build_mvp_dataset.py` with seed 20260901 and as-of 2026-10-13. Its output was regenerated on 2026-12-03 and matches the live store for the fields marked Generator.
* The live column is the read-only reading of 2026-12-03 around 11:30 UTC through the signed-in staff API. A difference is drift that a reset must correct by a compensating versioned change.
* Log case ids only. Do not copy resident names, phone numbers or addresses into logs or chat.

## Allowlist

A reset or check may touch only these entities:

* Cases ZF-2025-0031, ZF-2025-0029, ZF-2025-0030 and ZF-2025-0355.
* The 20-home sensor cohort listed under [Sensor cohort](#sensor-cohort).
* Aadi Kapoor rehearsal artifacts: the documents stored by `demo_document_seed` and the pending handoff on ZF-2025-0031.

Never touch roles, network, spend, model allowances, demo release limits, telemetry or ledger history. Fix a wrong ledger or release record with a new versioned record, not an edit or delete.

## Aadi Kapoor

| Entity | Field | Required value | Demo beat | Live 2026-12-03 |
| --- | --- | --- | --- | --- |
| Staff account | Role | Retrofit Programme Manager, app role `ZavaForward.ProgrammeManager` | Every employee beat | Matches |
| Staff account | Cases owned (`counts.mine`) | At least 50 open cases, as seeded; the exact count may be 133 on the full queue | 00:00 queue | 133 |
| Staff account | Open cases in the portfolio (`counts.open`) | 443 | Progress dashboard | 443 |

## ZF-2025-0031

Reference home for the missing-evidence story. Generator source: seed 20260901, as-of 2026-10-13.

| Field | Required value | Basis | Live 2026-12-03 |
| --- | --- | --- | --- |
| Stage | Waiting for block programme, 212 days in stage | Generator | Matches |
| Documents on file | EPC and Survey present | Generator | Seeded text files now present for all four kinds (drift) |
| Design | Need, not on file | Generator and runbook | Checklist reads present (drift) |
| Consent | Need, not on file | Generator and runbook | Checklist reads present (drift) |
| Assessment | Not done: the journey strip shows Earlier step not confirmed while the Design checklist entry is absent | Runbook route table | Strip showed Done on 2026-12-04 (drift, issue 2830) |
| Funding | Blocked: the evidence check lists Design and Consent as missing; funding route Not decided | Runbook | Funding status Draft ready, route Not decided (drift) |
| Resident agreement | Blocked until Consent is on file | Runbook | Not read separately |
| Owner | Aadi Kapoor | Demo overlay | Aadi Kapoor |
| Status | Aadi Kapoor accountable | Demo overlay | `handoff.accountable_owner` is Aadi Kapoor |
| Next action | Aadi Kapoor | Demo overlay | `waiting_on` reads Helen Marsden (drift) |
| Next action text | "Chase or escalate the overdue handoff to Miguel Garcia. Aadi Kapoor remains accountable." The same wording applies on ZF-2025-0029 with its own owner and receiver | Issue 2830 | Template fixed in code; old text read "Escalate overdue handoff to Aadi Kapoor; ... must keep chasing" on 2026-12-04 |
| Files on file | Only the seeded files, `epic113-probe-clean.txt` and `demo-assessment-ZF-2025-0031.txt`, plus the generated PDFs | Issue 2830 | `epc-43-twyford-close.txt` and `epic113-probe-pending.txt` were also present on 2026-12-04 (drift); `repair-baseline` retires them |
| Fixed queue rank | 27 (was 26 on 1 December); Wendy Robson ZF-2025-0331 is 7, Jack Armstrong ZF-2025-0032 is 28, Malcolm Lamb ZF-2025-0148 is 4, Linda Fenwick ZF-2025-0150 is 5, Hazel Hunter ZF-2025-0151 is 6 | Live 2026-12-04, `/api/ai/priority` | Matches |
| Handoff | Offered to Miguel Garcia, offered by Helen Marsden, unconfirmed (`answered_at` empty, state Offered) | Handoff seed | Matches |
| Handoff due | Overdue on `D`: due 2026-10-16T08:00Z, so 59 days overdue on 2026-12-14 | `demo_handoff_due_seed` | Matches; overdue on any date after 2026-10-16 |
| AI suggestions | 0 on the case | Issue request | Not proven; see research note |
| Sensors | Readings withheld: monitoring consent not granted | Consent mix below | `consent-withheld`, no readings |

### Gap check expected output

On ZF-2025-0031, Check Documents for Gaps must list Design and Consent as likely missing and EPC and Survey as likely present, with one model call. Each item shows its status and the chance that the item is present, for example "Consent: likely missing (chance present 1%)". The number is never the chance that the item is missing.

Source rule: an item cites a filed document only when a document of that kind is on file. Otherwise the source line reads "No Design document on file" (or the same for Consent), never the name of a file of another kind. The check reads every eligible file in one request, so a second call means a second request was made. It changes nothing on the case.

If the model call is not admitted, use the prepared result and say it is recorded evidence with its date. Abstain fallback: when the documents cannot be read or the call is refused, the answer must say it cannot tell and point to the manual checklist; it must not guess a finding. Run the check once; the decision deployment has capacity 1 and a second run straight away is refused as rate-limited.

`make demo-check --with-model-call` runs the gap check once on ZF-2025-0031 and asserts the pattern, the sources, one call and an unchanged case. Without that flag the row is NOT RUN.

Live reading of 2026-12-04 (see the [second live note](../../reference/research/issue-2781-live-2026-12-04-r2.md)): the Decision model is non-deterministic in practice and often returns 429. A full read of the two seeded files gave EPC uncertain, Survey and Design not above "likely present". The abstain path was seen live three times (`abstained`, `rate-limited`, all four items not checked, manual route). A partial read, where one readable file got a 429, used to report Survey and Consent "likely missing" from the EPC file alone; the check now reports `incomplete` and never calls an item missing when a readable file went unanswered. Do not promise the Design and Consent result live. Run the gap check at preflight, and if the answer is partial or abstained, show the dated prepared result and say so.

### Awaab's Law answer expected output

Asked as `What does Awaab's Law require for damp and mould?` with skill quality-evidence, on the ZF-2025-0031 case page and on the home page, the answer must state 24 hours, 10 working days and 5 working days, cite an Awaab's Law provision, make one model call and pass the source check. Each answer shows its conversation id (`CT-` and hex) in the usage line, so the Foundry conversation can be found by id. `python3 scripts/demo/check_demo_baseline.py --with-model-call` asks the question 3 times from each entry and reports FAIL for any run that misses a requirement or waits longer than 20 s (issue 2839; live runs before the change took 14 to 45 s). A checkout-source row confirms that `chat.js` shows the conversation id. Fallback: when the model is held or its draft fails the source check, the answer is quoted from the saved provisions with `Model calls: 0`; it is a rules answer, not a pass of this check. Evidence is in the [2828 research note](../../reference/research/issue-2828-live-2026-12-04.md).

### Gap check source rule

Each item's source names a document of that kind. When a kind has no matching document, the source says so (for example "No Design document on file"); it never cites `epc-certificate.txt` for Design or Consent. The probability is the chance the item is present, and the screen label reads, for example, "Consent: likely missing (chance present 1%)". One model call, case unchanged. Rehearsal 2026-12-04 observed 2 calls and EPC and Design uncertain; this rule is not yet met (open, see the [rehearsal report](rehearsal-fix-2026-12-04.md)).

### Briefing and second opinion (issue 2832)

| Field | Required value | Check |
| --- | --- | --- |
| Programme Manager briefing | API label "AI suggestion, not approved" with the screen wording Summarised by AI when source is `ai`; label Summary by rules when source is `template`; scope programme; either is correct | `Programme Manager briefing label follows its source` (needs `--with-model-call`) |
| Second opinion for Aadi | Order ZF-2025-0331, 0031, 0032, 0148, 0150 at fixed ranks 7, 27, 28, 4, 5; if written by rules it carries its validation failure code (`no_cited_items` on 2026-12-01) | `second opinion order and fixed ranks` and `rules fallback carries its validation failure code` |

### AI meter headroom rule

Before the panel the employee chat meter has at least 20 calls left in its 15-minute window. `make demo-check` cannot read the meter today (no GET exposes it), so this rule is checked by eye in the 09:00 UTC pre-flight and is open for tooling.

### Map and list count rule

See [Map and list counts](#map-and-list-counts) (issue 2831). On 4 December the live demo showed map 46, list 46 for the selection; the 14 and 12 of the rehearsal were viewport counts.

## ZF-2025-0029 resident choices

The adjacent Flat 1, not Kevin Bell's flat. Resident showcase, Resident choices panel.

| Field | Required value | Demo beat | Live 2026-12-03 |
| --- | --- | --- | --- |
| Optional AI help | Unchecked | 01:10 resident choices | Not readable from the staff API |
| Sensor sharing | Unchecked, so employee readings are withheld and the staff view must not show Reading out of date. Readings are not stored while sharing is off (option b, issue 2832) | 01:10 resident choices | 2026-12-04: `consent-withheld`, no readings, freshness not stale (matches) |
| Stage | Contact paused | Resident showcase | Matches |

Neither choice is consent to the works. The demo turns each choice on live, then reverts it. Do not present during a deploy; a busy message is the fail-closed answer.

## Sensor cohort

The cohort is these 20 homes: ZF-2025-0029, 0030, 0031, 0032, 0041, 0054, 0090, 0098, 0101, 0111, 0113, 0119, 0122, 0123, 0141, 0148, 0150, 0151, 0152 and 0153.

| Field | Required value | Demo beat | Live 2026-12-03 |
| --- | --- | --- | --- |
| Consent mix | 10 homes granted, 10 homes declined, no home without a control | 07:00 sensors | 2026-11-20 mix; not re-counted |
| Control window end (option b) | On or after 2026-12-21T00:00Z, which is `D` plus 7 days | Sensors on `D` | 2026-12-04T00:00Z (expires before `D`) |
| ZF-2025-0030 | Granted, latest reading under 15 minutes old at start | Newer-reading alternative | Readings `ok` but stale (1,742 s) |
| ZF-2025-0355 | Granted, quality check stage, 12 readings, two-axis chart, latest reading within 900 s | Quality telemetry | 2026-12-04 11:47 UTC: `ok`, `fresh`, 12 readings (matches); was stale on 2026-12-03 |
| ZF-2025-0031 | Declined or withheld, as in the table above | Programme view | Withheld |
| Freshness rule | Fresh means a reading within 900 seconds | Sensors | Both live reads exceeded it |

The planner in `tools/demo_consent_mix.py` fixes the window at 13 days from the apply slot. A window that ends on or after 2026-12-21 therefore needs an apply on or after 2026-12-08, or a window override that the tool does not yet offer.

## AI and telemetry

| Entity | Field | Required value | Demo beat |
| --- | --- | --- | --- |
| Law store | Sources and provisions | 16 sources and 1,313 provisions, reproduced from the register on 2026-12-03 | Grounded rules answer |
| Demo release | Approval id | `DEMO-PROFILE-RELEASE-2701`, a stand-in owner that grants no live authority | AI beats |
| Demo release | Validity | Covers 2026-12-14 09:00 to 11:00 UTC; the module caps a release at 400 days (owner approval 2026-12-07; it was 14), so the record in force before this change expires 2026-12-13T17:41Z and does not cover `D` | AI beats |
| Demo release | Re-issue | Never automatic. A person issues a new record, with a named approver, through `assistant_release.record`; the old record is superseded, not edited | AI beats |
| `assistant_events` | Checkpoint decision | Append-only. Record the row count and the newest event id before a reset and compare after; the count may only grow. No delete, update or truncate | Execution evidence |
| AI meter | Headroom (issue 2829) | At least 20 calls left in the current UTC quarter-hour window, at least 100 ledger rows left, rows left for the days to the panel at 3,000 rows a day (100,000 row cap since 2026-12-07; it was 50,000), and at most 10 alert rows in the last 3 hours. Read from `GET /api/ai/meter` (manager only). The hold seen in rehearsal was the row cap, not a call limit | Any live AI beat |
| Foundry traces | Retention | Never deleted. A missing trace is explained, not recreated | 01:20 Foundry conversation |
| Staff ledger and telemetry | Change method | Compensating versioned record only | All |

## Portfolio figure

The figure on the Progress dashboard is "N stalled cases, X of them missing Design or Consent evidence".

| Term | Definition | Value |
| --- | --- | --- |
| Population | Open cases in the generated dataset, seed 20260901, as-of 2026-10-13 | 443 |
| N | Open cases with more than 60 days in stage | 71 |
| X | Of those N, cases whose document list lacks Design or Consent | 39 |
| Subset | Of those N, cases lacking both Design and Consent | 24 |
| Inclusion | ZF-2025-0031 is counted in N, in X and in the subset | Yes |

Live `/api/stats` agrees on `open` (443) and `long` (71). X was not re-read live, because the seeded documents added by issue 2767 change the checklist of Aadi Kapoor's cases; quote X as a generator value and state that.

Query, over the generator output `cases`:

```text
N = count(c for c in cases if not c.closed and c.days_in_stage > 60)
X = count(c in N if not {Design, Consent} <= {d.kind for d in c.documents})
```

## Map and list counts

The Overview map count follows the viewport; the case list shows the whole selection. Rule (issue 2831, 4 December 2026 rehearsal): the two agree, or the map says how many matching homes are out of view. Live reads on 2026-12-04 for Waiting 60+ days in Newcastle upon Tyne: map 46, list 46 (selection of 443 open, 71 waiting). The rehearsal's 14 and 12 were viewport counts.

| Check | Expected |
| --- | --- |
| `/api/map` with the list filters | `selected` equals the list total |
| Overview, Waiting 60+ days, Newcastle upon Tyne | ZF-2025-0031 reachable in 5 clicks or fewer through the picker for homes that share a marker position |
| Read saved document dialog | Closes on a route change |

`scripts/demo/check_demo_baseline.py` reports these in the `map` area.

## Time values (option b)

| Value | Rule | On `D` = 2026-12-14 |
| --- | --- | --- |
| Case ages (`days_in_stage`) | Fixed by seed as-of 2026-10-13; they do not move with the clock | 212 for ZF-2025-0031 |
| Handoff overdue | Due 2026-10-16T08:00Z; overdue for any `D` after that | 59 days |
| Sensor control window end | `D` plus 7 days or later | 2026-12-21T00:00Z |
| Reading freshness | Reading within 900 seconds of the clock | Check in preflight at 09:00 UTC |
| Demo release validity | Issue a record that covers `D` with a named approver | Check in preflight |

## Reset rules

* Read first, then change. A check is read-only; an apply is a separate, recorded step run by the coordinator.
* Use compensating versioned changes and the repository tools (`demo_consent_mix`, `demo_handoff_due_seed`, `demo_document_seed`), each with its `inspect|apply|revert` pattern. Do not edit rows by hand.
* Print counts and case ids only.
* A reset that cannot restore a field states why; it does not weaken the requirement.

## Expiry extension (owner decision, 2026-12-03)

The owner approved extending every demo expiry to the end of December 2028 so the demo can run again after 14 December. Applied on the live demo SQL on 2026-12-03 and confirmed by read-back:

| Item | Value now |
| --- | --- |
| Sensor consent controls (20 homes, 10 granted, 10 declined) | Window ends 2029-01-01T15:00Z |
| `assistant_allowance` rows | 2028-12-31T23:59:59Z |
| Active `assistant_releases` records, including `DEMO-PROFILE-RELEASE-2701` | 2028-12-31T23:59:59Z (call and token limits unchanged) |

This supersedes the earlier rule not to re-issue the release. The reset dry run on 2026-12-03 reported no pending changes for ZF-2025-0029, 0030, 0031 and 0355.
