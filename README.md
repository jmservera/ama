---
title: AMA Case Study 48
description: Research and solution design for the Zava Forward retrofit programme
---

## Repository Purpose

This repository develops Case Study 48 into a research-backed proposal,
business requirements, agent architecture, delivery plan and presentation for
the Zava Forward retrofit programme at Zava North Homes.

> [!NOTE]
> Zava North Homes, Zava Forward and their organisational context are fictional
> and are used solely for this presentation exercise. Project reference
> documents treat Zava North Homes as the case organisation so the scenario
> can be analysed consistently and presented credibly.

## Run and Deploy Zava Forward

For a local demo, activate a Python 3.12 or newer virtual environment and run
these commands from the repository root:

```bash
python3 -m pip install -e src/core -e src/agents -e src/api
python3 tools/synthetic-data/retrofit-flow/zava-forward-year-one/generator/build_mvp_dataset.py --seed 20260901
python3 -m zava_forward.api
```

Open [the local workbench](http://127.0.0.1:8088) and sign in with a staff
account from the synthetic dataset and the password printed at startup.
The [local API guide](./src/api/README.md#run-it-locally) covers configuration
and data handling. Keep the local data file private and the service on
loopback.

* Azure demo: Follow the [setup sequence](./infra/README.md#reproducible-from-empty-deployment-sequence)
  for Azure prerequisites, private parameters, image publishing, Entra sign-in
  and synthetic fixtures. Use the
  [deployment script](./infra/scripts/deploy.py): review the what-if before an
  authorized apply. The [demo environment runbook](./infra/demo-single-environment-runbook.md)
  covers the single-environment profile; the [presenter runbook](./docs/capstone/demo/runbook.md)
  covers sign-in, preflight and fallback routes.
* Production planning: Start with the
  [deployment profile and release gates](./infra/README.md#deployment-profile)
  and the [production parameter template](./infra/parameters/prod.bicepparam),
  which needs approved environment-specific inputs. The
  [release workflow](./.github/workflows/src-deploy.yml) targets existing dev,
  test and pilot environments only. The demonstrator is not production
  accepted; see the [pilot-readiness decisions](./docs/adrs/0002-pilot-readiness-architecture.md).

## Spinning up the demo environment

Between demos the Azure demo is parked to avoid spend: the Container Apps run
at zero minimum replicas and the live IoT jobs are paused. All commands need
`az login` and use resource group `ama` (override with `ZF_RESOURCE_GROUP`).

1. Raise the minimum instances so there is no cold start:
   `tools/demo-scale.sh min 1` (check with `tools/demo-scale.sh status`).
2. Start the IoT simulator and receiver: `tools/demo-simulator.sh on`, then
   `tools/demo-simulator.sh run` to fire one simulator run now. Confirm with
   `tools/demo-simulator.sh status`.
3. Rebuild or refresh the demo data. These steps are idempotent and run inside
   the VNet on the deployed API image, for example through a Container Apps job:
   * Page embeddings for chat retrieval: `python tools/index-page-embeddings.py`
     with `ZF_LAW_STORE=mssql`, `ZF_LAW_BLOB_ACCOUNT_URL`, `ZF_LAW_BLOB_CONTAINER`,
     `AI_ENDPOINT` and `AZURE_CLIENT_ID` set. It reports `pages` and `embedded`.
   * Handoff due times: `python -m zava_forward.core.demo_handoff_due_seed inspect`,
     then `apply` (`revert` undoes it), with `ZF_STORE=mssql` and the SQL settings.
   * Sensor consent mix: `python tools/demo_consent_mix.py plan`, then `apply`.
4. Run the read-only check `python tools/demo_preflight.py` before presenting.

After the demo, run `tools/demo-scale.sh min 0` and `tools/demo-simulator.sh off`.
`off` sets a cron that never fires and saves the previous schedule in the job
tag `zf-paused-cron`; `on` restores it.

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
