---
title: Issue 2600 release records, role decision and OTLP spans (live demo, 2026-11-30)
description: Per-criterion evidence for the four legacy AI tasks, the briefing/read_document role decision and OTLP span visibility on the synthetic demo
ms.date: 2026-11-30
---

Scope: synthetic desktop demo, resource group `ama`. Read-only Azure queries only; no Azure resource, release row, role or secret was changed. Refs #2600.

## Finding

Legacy tasks (`priority`, `funding_draft`, `briefing`, `read_document`) are admitted with `live=True`
(`assistants.py`, release admission). `rai_release.missing_binding` then requires
`evidence_class == "actual"`, a named human `approved_by`, a `named_approval_id` (OQ-017), named-human
approved monitoring thresholds and a serving model equal to the bound `model_version`. A
`constructed-fixture` record cannot pass that check, and no named approval id for the demo exists in
the repository. Seeding such records would either stay denied or need an invented approval, which
would weaken the control, so none was written to the live SQL store.

Deployed bound inputs read from `ca-cutover-test-demo-api` (latest and latest ready revision
`ca-cutover-test-demo-api--0000253`, health `Healthy`): endpoint `aif-cutover-test-rzsrg`,
deployments `standard` (fast and strong), model `gpt-4.1-nano-2025-04-14`, `ZF_OTEL_EXPORTER=otlp`,
`ZF_OTEL_ENDPOINT=http://127.0.0.1:4318` with an `otel-collector` sidecar.

## Code delivered

`zava_forward.core.demo_release.provision` builds one bounded record per task (7 day default, 14 day
cap, 200 calls, 1,000,000 tokens) from `ai_registry.legacy_binding` and writes it only through
`assistant_release.record`. The named approver, email and approval id are required arguments with no
defaults. `test_demo_release.py` proves that the four tasks pass live admission once a named human
is supplied, that a constructed-fixture record is denied live, that placeholder approvers are
refused with nothing stored, and that expiry and an unattested model are enforced.

## Role decision

The Retrofit Programme Manager is not added to `briefing` or `read_document`. Evidence: the registry
names the Programme Manager as reviewer of every task, `permission_version` is a digest of the roles
so a widening revokes released records, and priority and funding_draft already admit the Programme
Manager. The demo uses a Coordinator account for the briefing and Read with AI steps. The owner may
reverse this; doing so needs new releases.

## Spans (read-only queries, 2026-11-30 about 13:45 UTC)

```text
AppRequests      n=669   newest 13:44:43Z   AppRoleName zava-forward-api, SDK otelc-unknown-lin-amd64
AppDependencies  n=1001  newest 13:44:46Z   names: db.transaction 736, publish agent-tasks 266, chat 14
AppRequests names: GET 668, POST 8   (route methods only; no document or prompt text)
```

## Per-criterion table

| Criterion | Status | Evidence or reason |
|---|---|---|
| Four tasks dispatch to the model live | Unproven | Live admission needs a named human approver and OQ-017 approval id that are not supplied; no release written. Builder and tests ready |
| Role decision recorded | Proven | This note and the runbook row |
| Read with AI reaches the model | Unproven | Needs an active `read_document` release and a Coordinator, Grants or Quality account on a `synthetic_safe` or `reviewed_redacted` document |
| Spans visible in appi-cutover-test | Proven | Counts above from the `log-cutover-test` workspace tables; names are content-free |
