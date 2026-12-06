---
title: Terra token usage on the evaluation deployments (2026-12-06)
description: Read-only Azure Monitor split of prompt and generated tokens by deployment for the Foundry account behind the cutover demo, with derived tokens per request and caveats
ms.date: 2026-12-06
---

## Scope

Read-only observation of Azure Monitor metrics for the Foundry account `aif-cutover-test-rzsrg` (resource group `ama`) over the 2 days ending 2026-12-06T17:56Z. No deployment, setting or secret was read or changed. This is observed usage, not a bill, not a settled cost and not a count of accepted outcomes.

## Command

```bash
az monitor metrics list --resource <account-resource-id> \
  --metric ProcessedPromptTokens|GeneratedTokens|AzureOpenAIRequests \
  --interval PT1H --aggregation Total \
  --filter "ModelDeploymentName eq '*'" \
  --start-time 2026-12-04T17:55Z --end-time 2026-12-06T17:55Z
```

Hourly totals were summed per `ModelDeploymentName`.

## Result

| Deployment | Requests | Prompt tokens | Generated tokens | Prompt per request | Generated per request |
| --- | --- | --- | --- | --- | --- |
| eval-terra | 68 | 122,775 | 16,510 | about 1,806 | about 243 |
| eval-luna | 149 | 319,405 | 68,423 | about 2,144 | about 459 |
| standard (nano) | 4,492 | 9,572,146 | 759,054 | about 2,131 | about 169 |

The `gpt-6.2-sol` judge deployment (2,075 requests), the `text-embedding-3-small` deployment (2,556 requests) and `resident-mini` (0) have their own rows and are excluded from the table.

Terra: about 2,048 tokens per request, of which about 88.1 percent are prompt tokens and 11.9 percent generated tokens. At the list prices in [AI Tokenomics](../resources/ai-tokenomics.md#terra-luna-and-nano-list-prices-in-gbp-2026-12-06), the measured Terra total (122,775 in, 16,510 out) is about GBP 0.157 at list price.

## Caveats

* The `standard` row covers every call to that deployment in the window, not only the evaluation runs, so its per-request figure is not an evaluation figure.
* The metric does not state whether reasoning tokens are included in generated tokens or whether cached prompt tokens are counted at full volume. Treat the split as indicative and the cost as an upper-bound style estimate, not a settled cost.
* Sixty-eight requests is a small sample from one evaluation prompt set; the figure does not transfer to the 13,768 tokens per task planning assumption, which describes a different task shape.
* Log Analytics and the AI consumption ledger were not queried here.
