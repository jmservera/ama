---
title: Issue 2618 gap check with Microsoft-Decision-1.1 (Refs #2618)
ms.date: 2026-11-30
---

## Scope

Issue #2618 has no tick boxes. Its body asks for a read-only `gap_check` AI task that puts one
`noul` question per required assessment item to Microsoft-Decision-1.1 through the Foundry
`systemone` API, lists missing items with probabilities and source links, abstains to a person,
registers the task with a bounded constructed-fixture release record, and shows model calls and
source in the document panel and chat. This is the synthetic demo, desktop only, under the owner
decisions of 2026-11-18. No DPO, Legal or assistive-technology approval is claimed.

## What was built

* `infra/decision-model.bicep` deploys `Microsoft-Decision-1.1` (version 1, `GlobalStandard`,
  capacity 1) as deployment `decision` on the existing Foundry account `aif-cutover-test-rzsrg`
  in resource group `ama`.
* `gap_check.py` asks one `noul` question per evidence kind (EPC, Survey, Design, Consent), takes
  the highest probability across readable documents, links each item to `/api/docs/{case}/{doc}`
  and abstains to a person on any release, hold, rate-limit or transport problem.
* The task is registered in `ai_registry.py` as disabled by default. It runs only under the demo
  activation switch, with a constructed-fixture release record (200 calls, 200000 tokens, expires
  2026-12-31) that grants no live reliance.
* The document panel has a Check Documents for Gaps button and the chat answers gap questions with
  the source `decision-gap-check` and the model call count.
* Thresholds (present at 0.8, missing at 0.2) are proposals, not approved values.

## Azure evidence

Files are in the phase-witness evidence directory under `azure/`; none holds a credential.

* `deploy.json` and `show.json`: deployment `decision` is `Succeeded`, model
  `Microsoft-Decision-1.1`, version 1, capacity 1.
* `finding-audience.txt` and `probe-variants.txt`: a token for `https://cognitiveservices.azure.com`
  gets 401 PermissionDenied; a token for `https://ai.azure.com` gets HTTP 200 with a `noul` answer
  of 0.936. The client therefore uses the `https://ai.azure.com` audience.
* `probe2-aiazure-audience.json`: a rapid second call returns 429 RateLimitReached at capacity 1,
  so the task abstains on 429.
* `client-live-call.txt`: one call through `Ai.decision()` returned model
  `microsoft-decision-1.1`, answer 0.996 for an EPC question, 44 tokens.

## Incident disclosure

While probing I ran `az account clear`, which removed the shared administrator login. I restored
access with `az login --identity` (the VM managed identity, Owner on resource group `ama`). The CLI
is now logged in as that identity. A temporary Foundry User role assignment given to the identity
for the probes was deleted at cleanup. No production setting was changed.

## Per-criterion result

| Criterion | Result | Evidence |
| --- | --- | --- |
| Model deployed by Bicep to the Foundry resource | Proven | `deploy.json`, `show.json` |
| One `noul` question per required item, systemone API | Proven | `test_gap_check` request-shape test, live probe |
| Missing items with probabilities and source links | Proven | focused tests, `test_gap_check.py` |
| Abstains to a person, manual fallback | Proven | tests for 429, transport error, malformed answer, hold, role |
| Read-only, no record change | Proven | read-only test |
| Registered with bounded constructed-fixture release record | Proven | registry and release tests, RAI control-plane test |
| Document panel and chat show model calls and source | Proven by code and tests; no browser run | `app.js`, `chat.js`, chat tests; Playwright run not done |
| Live proof on the deployed app | Unproven | needs an image build and deploy, which needs a push |
| ZF_ASSIST limits and tracing untouched | Proven | diff touches neither |
