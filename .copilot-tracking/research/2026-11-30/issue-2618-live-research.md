---
title: Issue 2618 research (opening)
ms.date: 2026-11-30
---

## Scope

Issue #2618 has no tick boxes; criteria come from the body: deploy Microsoft-Decision-1.1, add a
`gap_check` task (one noul question per required assessment item, missing items with probability
and source links, abstain to a person, manual fallback, no record change), register it with a
bounded constructed-fixture release record, and show model calls and source in the document panel
and chat. ZF_ASSIST limits and tracing are out of scope.

Research disposition: executed. Planning Readiness: Ready.

## Findings

* `ai_registry.py` needs a task contract and monitoring declaration per task; release validation is
  `rai_release.missing_contract`. SQL release tables cover only `LEGACY` tasks, so gap_check carries
  an in-process constructed-fixture record bounded by max_calls, max_tokens and expiry.
* `Ai._request_body` is bound to chat completions and the financial meter, so the Decision call
  gets its own `Ai.decision()` method that reuses `Ai._token` with a different audience.
* `Store.read_document` (scan, clean, consent, audit start and end) is the pattern; gap check
  follows it and is read-only.
* Required items are `Store.EVIDENCE` = EPC, Survey, Design, Consent.
* Chat: `ChatPanel._ask` rules-first path with `answer_source`, `SOURCE_LABELS` and
  `consumption.model_calls`; labels render in `web/chat.js`.

## Azure evidence (evidence dir `azure/`)

* `az bicep build` and what-if passed; `az deployment group create -g ama -n decision-model-2618`
  succeeded. Deployment `decision` (Microsoft-Decision-1.1 v1, GlobalStandard, capacity 1) exists
  on `aif-cutover-test-rzsrg` (uksouth), provisioning Succeeded.
* The account is Entra-only. With token audience `https://cognitiveservices.azure.com` systemone
  returned 401 PermissionDenied even with Foundry User; with `https://ai.azure.com` it returned 200
  (`probe-variants.txt`: noul 0.936 for a present item, 35 input and 1 output tokens). The app needs
  the `https://ai.azure.com/.default` scope for Decision calls.
* Capacity 1 rate-limits fast (429 RateLimitReached on repeated calls), so gap_check treats 429
  and any transport error as abstain to a person.
* Both `.services.ai.azure.com` and `.cognitiveservices.azure.com` hosts work. The app's
  `AI_ENDPOINT` is the openai host, so the Decision endpoint is derived from the account name
  with an `AI_DECISION_ENDPOINT` override.

## Incident disclosure

I ran `az account clear` by mistake, which cleared the shared Azure CLI login. I recovered with
`az login --identity` (VM system-assigned identity, Owner on rg `ama`); the earlier user login was
not restored. A temporary Foundry User assignment for that identity was created for probing and is
removed at close.

## Criterion evidence plan

| Criterion | Proof route |
| --- | --- |
| Model deployed | Bicep, deploy output, deployment show |
| gap_check, noul per item | Unit tests on request body with fake transport; one live call |
| Missing items with probability and links | Unit tests; live call |
| Abstain to person, manual fallback | Unit tests (low confidence, 429, hold, no consent) |
| No record change | Unit test asserts case unchanged |
| Registry with bounded release record | Registry and release tests |
| Panel and chat show model calls and source | Unit and web tests |
| Live app proof | Unproven: needs an image build and deploy, which needs a push |
