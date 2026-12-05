---
title: AMA Case Study 48
description: Research and solution design for the Zava Forward retrofit programme
---

## Repository Purpose

![Capstone rubric score](./.github/rubric/scores/badge.svg)

The badge shows the latest recorded [capstone rubric score](./.github/rubric/README.md).

This repository develops Case Study 48 into a research-backed proposal,
business requirements, agent architecture, delivery plan and presentation for
the Zava Forward retrofit programme at Zava North Homes.

> [!NOTE]
> Zava North Homes, Zava Forward and their organisational context are fictional
> and are used solely for this presentation exercise. Project reference
> documents treat Zava North Homes as the case organisation so the scenario
> can be analysed consistently and presented credibly.

## Core Documents

* [Project Knowledge Base](./docs/reference/README.md), the index for all
  evidence, research, method and project memory
* [Original Case Study 48](./docs/case_study_48_original.md)
* [Case Study 48 Addendum](./docs/case_study_48_addendum.md)
* [Agentic Retrofit Programme BRD](./docs/brds/agentic-retrofit-programme-brd.md)
* [Zava Forward Workbench PRD](./docs/prds/zava-forward-retrofit-programme-demonstrator.md)
* [Azure architecture](./docs/adrs/0001-azure-architecture.md) and
  [pilot-readiness decisions](./docs/adrs/0002-pilot-readiness-architecture.md)
* [Working MVP and current limits](./src/api/README.md)
* [Source projects, package boundaries and CI cut-over](./src/README.md)
* [Deployment and identity initialization](./infra/README.md)
* [Branding migration and historical exceptions](./tools/rename-zava.md)
* [Housing Association Primer](./docs/reference/research/sector/housing-association-primer.md)
* [Company Profile Research](./docs/reference/research/company/company-profile-research.md)
* [UK Social Housing Baseline Research](./docs/reference/research/sector/uk-social-housing-baseline-research.md)

## Spinning up the demo environment

Between demos everything is parked to avoid spend: the container apps run at
zero minimum replicas and the live IoT jobs are paused. All commands need
`az login` and use resource group `ama` (override with `ZF_RESOURCE_GROUP`).

1. Raise the minimum instances on the Container Apps so there is no cold start:
   `tools/demo-scale.sh min 1` (check with `tools/demo-scale.sh status`).
2. Start the IoT simulator and receiver: `tools/demo-simulator.sh on`, then
   `tools/demo-simulator.sh run` to fire one simulator run now. Confirm with
   `tools/demo-simulator.sh status`.
3. Rebuild or refresh the demo data (idempotent, run inside the VNet on the
   deployed API image, for example through a Container Apps job):
   * Page embeddings for chat retrieval: `python tools/index-page-embeddings.py`
     with `ZF_LAW_STORE=mssql`, `ZF_LAW_BLOB_ACCOUNT_URL`, `ZF_LAW_BLOB_CONTAINER`,
     `AI_ENDPOINT` and `AZURE_CLIENT_ID` set. It reports `pages` and `embedded`.
   * Handoff due times: `python -m zava_forward.core.demo_handoff_due_seed inspect`,
     then `apply` (`revert` undoes it), with `ZF_STORE=mssql` and the SQL settings.
   * Sensor consent mix: `python tools/demo_consent_mix.py plan`, then `apply`.
4. Run the read-only check `python tools/demo_preflight.py` before presenting.

After the demo, run `tools/demo-scale.sh min 0` and `tools/demo-simulator.sh off`.
`off` pauses the jobs by setting a cron that never fires and saves the previous
schedule in the job tag `zf-paused-cron`; `on` restores it.

## Source cut-over archive

The owner signed off cut-over (#201) on 2026-10-27. The remaining `mvp/`
pointer is retired; `prototype/` was already retired. Current code, tests,
images and run instructions are under [src](./src/README.md).
The annotated archive tag `v0.21.0` follows the BRD version at cut-over
and targets `65a514ed20e97816dbf47e9fb981ab4cfe40597d`, the last commit before
pointer deletion. Earlier executable content remains in that commit's history.
The tag is published on `origin` (checked 2026-11-17). The GitHub release the
owner decided on 2026-10-15 does not exist yet; the owner publishes it.

See the [dated cut-over record](./docs/architecture/cutover-evidence-pack.md#owner-authorized-directory-retirement-2026-10-27)
for reference exceptions and remaining acceptance boundaries. Workflow/check
names are unchanged.
