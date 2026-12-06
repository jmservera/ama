---
title: UK and EU deployment options for the demo language models (2026-12-06)
description: Which Azure OpenAI deployment types each region offers for the demo models, what Microsoft says each type does with prompts, and the open data residency decision
ms.date: 2026-12-06
---

Synthetic demo only. This note records what the subscription catalogue and Microsoft's documentation showed on 2026-12-06. It draws no legal conclusion. The residency choice for any production use belongs to the DPO and Legal.

## Why it matters

The demo runs Terra (`gpt-6.1-terra`), nano (`gpt-4.1-nano`) and `text-embedding-3-small` in `uksouth`. The deployment type decides where prompts and responses are processed, which bears on UK GDPR transfer and processing questions. The model choice itself is in the [demo model selection note](../../capstone/pitch/demo-model-selection-2026-12-06.md).

## What Microsoft says

Source: [Understanding deployment types in Microsoft Foundry Models](https://learn.microsoft.com/azure/ai-foundry/foundry-models/concepts/deployment-types) (page dated 2026-08-06, read 2026-12-06).

* Data stored at rest remains in the designated Azure geography for every deployment type.
* Global types (`GlobalStandard`, `GlobalProvisionedManaged`, `GlobalBatch`): inference data may be processed in any Azure region.
* Data Zone types (`DataZoneStandard` and the provisioned and batch variants): processed only within the Microsoft-specified zone, which is US, EU or APAC. There is no UK data zone.
* Standard and regional provisioned types: prompts and responses are processed within the customer-specified Azure geography, and might be processed between regions within that geography for operational purposes.
* Deployment types arrive in a set order: Global first, then Data Zone, then geography-based, with no guaranteed date for the last.

Difference from the catalogue: the page says "Azure geography" for Standard. The catalogue shows that in `uksouth` this type exists for only four models, so the documented option is available for the UK but not for the models the demo uses.

## Catalogue by region

Retrieved 2026-12-06 with `az cognitiveservices model list -l <region>` against the demo subscription (Azure OpenAI kind). The catalogue shows what this subscription can deploy that day and can change.

| Region | DataZoneStandard | Standard (regional) | Everything else |
| --- | --- | --- | --- |
| `uksouth` | None | `gpt-4o` (2024-11-20), `gpt-4.1-mini`, `text-embedding-ada-002`, `text-embedding-3-large` | `gpt-4.1-nano`, `gpt-4.1`, `gpt-5.x`, `gpt-6.x` (including Terra and Luna) and `text-embedding-3-small` are GlobalStandard, or provisioned, batch or developer tier only |
| `ukwest` | None | None | No Standard or DataZoneStandard models listed |
| `swedencentral` | `gpt-4.1` family, `gpt-5` family, `gpt-5.6`, `gpt-6.x` family including `gpt-6.1-terra`, `gpt-6-luna`, `gpt-6.2-sol`, `text-embedding-3-small` and `-3-large` | Not recorded | Not recorded |
| `francecentral` | Same as `swedencentral` | Not recorded | Not recorded |

## What this means for the demo

* Terra, nano and `text-embedding-3-small` in `uksouth` run as GlobalStandard. Prompts and responses may be processed in any Azure geography; data at rest stays in the resource region.
* A UK-only processing guarantee is currently possible only with the regional Standard type, and only for `gpt-4o`, `gpt-4.1-mini`, `text-embedding-ada-002` and `text-embedding-3-large`. Terra is not among them.
* The EU Data Zone (`swedencentral`, `francecentral`) offers Terra, Luna and `text-embedding-3-small`. That gives EU processing, not UK processing.
* The demo uses synthetic data only, so no resident data is exposed today.

## Open item

Choose the production deployment type and region. Options are a UK-only model on the regional Standard type, an EU Data Zone deployment with Terra, or Global with a documented transfer basis. The decision needs a named DPO and Legal owner, a re-run of the grounded question set on any model that changes, and a fresh catalogue check, because availability moves.

## Related

* [Terra, Luna and nano list prices in GBP](../resources/ai-tokenomics.md#terra-luna-and-nano-list-prices-in-gbp-2026-12-06) (`uksouth` GlobalStandard, 2026-12-06), and the [per-home range and value comparison](../../capstone/pitch/tokenomics-cost-per-home-vs-value.md).
* [Terra token usage on the evaluation requests](./terra-token-usage-2026-12-06.md) gives the measured input and output split.
* Capstone page 67, "Model price, quality and where prompts are processed", shows these findings.
