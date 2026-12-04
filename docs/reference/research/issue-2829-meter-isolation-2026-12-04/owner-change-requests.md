---
title: Issue 2829 owner change requests (not applied)
description: Prepared, unapplied requests for the Log Analytics Reader role and the proactive scanner during the panel window
ms.date: 2026-12-04
---

Nothing in this file was applied. Each request needs the named approver to act. Object ids are placeholders by design; the presenting account is not recorded in the repository.

## Request 1: Log Analytics Reader for the presenting account

| Field | Value |
| --- | --- |
| Why | The 01:20 Foundry conversation needs the presenter to read trace spans for a chat turn. On 2026-12-04 no Log Analytics Reader assignment is listed on either resource, and the trace was only readable with the owner account |
| Role | Log Analytics Reader |
| Scope | Only `log-cutover-test` and `appi-cutover-test` in resource group `ama`; not the resource group or subscription |
| Principal | `<presenter-object-id>`, to be confirmed by the owner |
| Approver | The repository owner (jmservera) as subscription Owner; the presenter confirms the account |
| Removal | Delete the assignment after the panel on 2026-12-14 |

Command for the approver to review and run (not run here):

```bash
az role assignment create --assignee-object-id <presenter-object-id> \
  --assignee-principal-type User --role "Log Analytics Reader" \
  --scope /subscriptions/<subscription-id>/resourceGroups/ama/providers/Microsoft.OperationalInsights/workspaces/log-cutover-test
```

Repeat with the `appi-cutover-test` component scope (`Microsoft.Insights/components`).

Fallback while this is pending: the scrubbed trace `trace-CT-82ac2ffe51314e33-scrubbed-2026-12-04.json` in this folder (message content removed, subscription id replaced).

## Request 2: pause or slow the proactive scanner for the panel window

| Field | Value |
| --- | --- |
| Why | The scanner is background traffic, but on 2026-12-04 it is 2 to 4 percent of calls and 0 alerts were written. This is a precaution, not a fix for a current fault |
| Change | Set `ZF_ASSIST_PROACTIVE=0` on `ca-cutover-test-demo-api` from 2026-12-14 08:00 UTC until the panel ends, then restore `1` |
| Effect | No scanner calls or alert rows during the panel; chat and briefing are unaffected |
| Risk | Proactive suggestions do not appear; the demo script does not rely on them |
| Approver | The repository owner (jmservera) |

## Request 3: limit raise

Not requested. The per-window limit is 1,000,000 calls and 100,000,000,000 tokens against a worst observed 821 calls in a day, and the hold in rehearsal came from the 10,000 row cap that issue 2822 already raised to 50,000. Rows left on 2026-12-04 are 39,722 against a need of about 19,000 to 29,000 for the next ten days.

## Request 4 (follow-up, needs a code decision)

De-duplicate repeated alert rows (3,419 of 10,278 rows, 33 percent). It changes append-only audit semantics, so it needs an owner decision and a separate issue.
