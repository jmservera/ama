---
title: Monitoring candidates and operator runbooks
description: Source-only alert catalogue, proposed routing, safe responses and unresolved monitoring acceptance
ms.date: 2026-11-30
ms.topic: how-to
---

## Status and Authority

Refs #146. These are authored Bicep/workbook/runbook candidates, not a deployment,
operator appointment, privacy approval or operational release. No issue criterion
is ticked by this document. Existing resources are described from source, not a
fresh Azure inventory. Thresholds already in source are not re-approved here.

The proposed accountable role for technical alerts is the Digital service owner;
Finance owns proposed budget response, and the competent task owner with Safety
and Assurance owns proposed harm response. These are routing proposals, not named
human appointments. Before activation the owner must record actual primary and
backup appointees, acknowledgement/escalation limits and coverage, approved
thresholds/windows/recipients and dated signal verification. Missing appointments
or approvals mean Blocked. Do not send resident/case data in alerts or Teams.

Live note (2026-11-26): a read-only inventory of resource group `ama` found the
job, IoT, poison-queue and AI-limit rules installed and enabled in the demo
estate, so the "disabled candidate" wording below describes the source default,
not that estate. Installed and enabled is not fired or delivered. See
[the 2026-11-26 note](../docs/reference/research/issue-146-live10-monitoring-2026-11-26.md).

New rules in [operationalMonitoring.bicep](./modules/operationalMonitoring.bicep)
are disabled by default. `enableCandidateMonitoringAlerts=true` only enables
them when `monitoringApprovalReference` is nonempty after trimming; this is a
source guard, not verification of the referenced approval. Do not enable them
until actual approval and a separately authorized signal/notification drill are
reviewed. The poison-queue and AI-limit rules also need their own switches (see
[New Disabled Queue and AI Candidates](#new-disabled-queue-and-ai-candidates)). Their proposed thresholds are exercise candidates, not live limits.
Existing rules/notifications retain their source enablement; the new switch
does not disable, reapprove or attest to any of them.

No Azure command, paid inference, real dataset or secret access is required by
this authoring delivery. Future provisioning/activation is a separate action.
Keep all resource operations inside `ama`; never delete that resource group.

## Explicit OTLP Instrumentation (2026-11-16)

The API and active queue worker contain an opt-in, manually instrumented OTel
layer. This is source and offline synthetic evidence, not deployed Azure
coverage or accepted PRD SLOs. Existing Application Insights settings do not
enable it. Agent 365 remains a future proposal, not an installed SDK or live
governance service.

### Enablement and privacy boundary

Install `zava-forward-core[telemetry]` with pip for a local package deployment.
API/worker image locks already include SDK/OTLP HTTP dependencies; other core
consumers require only the API and are not newly initialized.

| Setting | Contract |
|---|---|
| `ZF_OTEL_EXPORTER` | `none` (default) or `otlp`; anything else fails startup |
| `ZF_OTEL_ENDPOINT` | Explicit OTLP HTTP base URL, HTTPS except loopback HTTP; no credentials, query or fragment |
| `ZF_OTEL_HEADERS` | Optional JSON authentication headers with bounded ASCII names/nonempty printable values and no leading whitespace, injected through approved secrets; never paste values in evidence |
| `ZF_OTEL_ENVIRONMENT` | `local` default, or `test`, `development`, `staging`, `production` |
| `ZF_OTEL_SAMPLE_RATIO` | Finite 0-1 root ratio, default 1; children inherit their parent's sampled decision |

The exporter adds `/v1/traces` and `/v1/metrics` to the base URL. Approve
collector identity, TLS/network restrictions, destination region, access,
retention, volume/cost and deletion before enabling it. Plaintext HTTP is local-only.
Disable the setting and restart to roll back exports; do not remove audit records.

The separate Bicep `enableAgentTelemetry` setting defaults to `false`.
When enabled, deployed API/worker apps receive a loopback collector and explicit
OTLP settings. Each collector selects only its app's user-assigned identity;
`Monitoring Metrics Publisher` is granted at the connected Application Insights
component only for provisioned collectors. The collector uses `azureauth` and
the `https://monitor.azure.com/.default` scope, not local-key authentication.
The immutable contrib `0.166.0` image was configuration-validated and scanned
for fixable HIGH/CRITICAL vulnerabilities on 2026-11-30 with no findings.

The development parameter example opts in; other examples retain the disabled
default. This does not activate tasks, model access or the standby queue worker.
Public Foundry browsing and public monitoring queries have separate switches;
ingestion still uses private connectivity. Deployment configuration and an
empty successful query are not proof of stored agent spans or portal rendering.

Only service/version/environment/SDK resources, the deployment's Foundry project
resource ID and closed operation, capability, method, status and error
classifications are emitted. No host/user/process
detectors, SQL text, dynamic HTTP paths, payloads, prompts, completions, model
reasoning, exception events, business identifiers or hashes of them are added.
W3C propagation accepts bounded version-00 `traceparent` only; no baggage or
tracestate is forwarded. Context is diagnostic, never permission or release evidence.
Structured console records pass through the existing guarded LogRecord path;
caller extras are discarded, trace IDs come from active context and SDK
diagnostics with destination/error details become fixed messages. `print` is
outside that guard; this is not a claim that arbitrary application text is safe.

Direct Azure Monitor exporter support is deliberately deferred. Inspection of
version `1.0.0b59` found hostname/locale enrichment and SDK statistics/configuration
traffic separate from the supplied resource. No exporter was started in that
inspection. Do not patch private vendor globals or assert that deleting resource
attributes suppresses its envelope metadata. An Azure collector/backend route
needs separate compatibility and privacy verification.

### Foundry attribution and external catalogue

ACA execution can remain on ACA. Foundry
[external registration](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/register-external-agent)
links agent metadata and telemetry; it does not host, proxy or invoke the runtime.
The five capability records, `employee-assistant`, and the seven
workbench AI/decision workflows (`briefing`, `message`, `summary`, `priority`,
`funding-draft`, `read-document`, `gap-check`) identify actual application
workflows hosted by `containerapps.bicep`, not the research role agents. Foundry's catalogue status is not worker activation,
release approval or a successful model result.

The trace-only collector processor adds the exact
`microsoft.foundry.project.id` ARM resource ID. For named application workflow
spans it sets `gen_ai.agent.id` to the capability, changes the span name to
`invoke_agent <capability>` and sets `gen_ai.operation.name=invoke_agent`.
Those spans also carry `gen_ai.provider.name` (default `azure.ai.openai`), which the OpenTelemetry GenAI conventions require on `invoke_agent`. The registration's `otel_agent_id` must match that stable ID. Metrics retain
their existing conventions. Processor errors propagate rather than silently
discarding attribution.

Employee assistant chat uses an `employee-assistant` root workflow. General
is a skill of that runtime; validated selected/routed specialist work has a
nested workflow with its existing capability identity. Both stored and
unapproved-storage rules-only turns are traced. Only actual provider calls
produce model spans. In particular, a rules-based final reply after source-check
withholding does not erase a model attempt or its existing consumption receipt.
Messages, case/user/thread identifiers and exception text are not added.

The app's AI observability counter page is separate from this pipeline. On
2026-11-30 it returned `status=blocked` and `metrics=null` while authenticated
project-tagged traces were arriving. Its SQL reconstruction encountered
19,818 persisted events against `MAX_CHECKPOINT=10000`. This tracing repair
does not change that bound or erase audit history; unavailable app counters
do not establish missing Foundry trace export.

On 2026-11-30, the actual Foundry viewer query excluded an existing operation
with 18 stored spans because none carried project attribution; four were
GenAI and two carried an agent name. Query permissions, transport, project
matching and agent matching are separate checks. Historical spans are not
retroactively corrected by a collector update.

Under owner-approved D16, corrected collectors were read back at API revision
255 and standby worker revision 12 with primary containers unchanged. All five
external records were created, read back and reused without new versions on
rerun. They are visible in the Foundry Agents catalogue. A new bounded synthetic
operation `864edc163e6c4cdd8d847bcf0515e29e` contains actual project-attributed
`invoke_agent stock-prioritisation` and `chat` spans. A point-in-time query found
18 stored spans, all 18 project-tagged, two agent-ID matches and two model spans.
The signed-in Foundry agent trace detail opened its trajectory and metadata:
matching project/agent IDs, two chat calls and timeout errors were visible.
The task ended failed after two permitted attempts. The viewer's aggregate
Completed label and zero displayed tokens do not prove a successful proposal,
zero consumption or measured cost; it displayed No price.

The existing deployment wrapper performs conditional, idempotent registration
after successful deployment. See [the deployment guide](README.md#foundry-trace-queries)
for the direct-ARM command and failure behavior. The REST contract uses API
`v1` and explicitly opts into `ExternalAgents=V1Preview`; conflicts with existing
non-external records fail without overwrite.

External registration supports agent traces and eligible trace-based evaluation.
It does not currently support Foundry human evaluation or AI red teaming
(Microsoft guide checked 2026-11-30). Message content remains excluded, so these
traces alone do not prove conversational quality. Native hosted sessions,
runtime endpoints or other evaluation requirements need a separate hosting
decision; they are not required to populate this catalogue and trace viewer.

### Coverage and evidence matrix

| Boundary | Source behavior and offline evidence | Remaining gap |
|---|---|---|
| API HTTP | Method/status SERVER spans; keep-alive parent/reset regression | Deployed ingress propagation and authorized collector receipt |
| SQL-backed proposal queue | `other_sql` PRODUCER attempt, stored optional parent, unchanged task/fence/release authority | Not a new cloud-queue publisher; repeated enqueue can reuse a task |
| In-process proposal execution | Application-controlled `invoke_workflow`, copied provider-thread context; synthetic audit/trace join and failure regressions | Live activation/restart/operational acceptance |
| Active standalone worker | Service Bus CONSUMER, workflow, provider thread and post-back CLIENT correlation; optional backward-compatible carriers | Route remains independently gated; real queue/identity/API receipt unperformed |
| Core `Ai._request` | GenAI client span; settled receipt token counts only; failures contain no exception payload | Other/custom provider adapters are not universal metering coverage |
| Agent SQL transactions | Database-system classification and protected event `trace_context` JSON, no DDL change | Existing SQL access/retention duties still apply |
| Orchestrator/importer/IoT/resident adapters | Existing behavior and authorities unchanged | Broader job/scenario and adapter instrumentation inventory deferred |
| Harm, billing, meaningful explanations | Existing incident/release/consumption/audit controls remain authoritative | Automatic harm monitors, invoice reconciliation, named owners, meaningful user explanation acceptance and live drills unproved |

The existing protected `assistant_events.body.trace_context` contains random
`trace_id`/`span_id` values. An authorized investigator first locates the
restricted task/audit record, then filters the collector on that trace ID.
No case/task/meter/source identifiers are exported to construct this join.
Keep the task snapshot, release/source versions, consent, human review and meter
liability in the protected store; tracing does not replace them.

### Metrics and safe synthetic receipt

Histograms in seconds are `http.server.request.duration`,
`gen_ai.invoke_agent.duration` (operation `invoke_workflow`) and
`gen_ai.client.inference.duration` (`chat`). Explicit boundaries are
`0.01 * 2^i` for `i=0..14`; retain count, sum and buckets. Validated settled
tokens use `gen_ai.client.inference.usage.input_tokens` and `.output_tokens`
counters, unit `{token}`. These development GenAI names follow the maintained
[agent](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md),
[duration](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md)
and [token](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-token-metrics.md)
conventions retrieved 2026-11-16; do not substitute the moved/stale generic
`gen_ai.client.operation.duration` examples.

Invocation histogram counts are completed attempts, including failed attempts.
Each retry is a separate attempt, not another completed business scenario.
Started-but-incomplete/cancelled work cannot be inferred as zero from completed
histograms; use protected task states/audit over an explicit UTC window and
retain unknown/incomplete denominators. A busy/stopped worker entrypoint is not
a successful proposal. Do not calculate accepted scenario-completion p95,
availability or an error budget from these invocation metrics alone.

Batch queue is 512 spans, batch size 128, delay 5 seconds and exporter timeout
5 seconds. Metrics export every 60 seconds with a 5-second timeout. Shutdown
waits at most 5 seconds and reports a missed deadline; process exit can lose
pending diagnostics. Exporters use memory, not offline disk persistence, and
failures do not extend leases, release slots or trigger provider retries.
At reduced head sampling, late errors can be absent; no claim to retain all
error traces. Collector tail policies and resource budgets require approval.

After installing the existing component dev extras, run only synthetic,
in-memory SDK tests, with no exporter/model endpoint enabled:

```bash
cd src/core
python3 -m unittest discover -s tests -p test_telemetry.py -q
python3 -m unittest discover -s tests -p test_diagnostic_logging.py -q
cd ../agents
PYTHONPATH=../core/tests python3 -m unittest discover -s tests -p test_dispatch.py -q
cd ../api
PYTHONPATH=../core/tests:../agents/tests python3 -m unittest discover -s tests -p test_keepalive.py -q
PYTHONPATH=../core/tests:../agents/tests python3 -m unittest discover -s tests -p test_assistants_dispatch.py -q
```

Retain command/result counts, source revision, real SDK span parent graph,
serialized canary absence and the unchanged timeout/slot/audit assertions.
These checks use synthetic stores/providers and in-memory exporters, not paid
inference or a cloud receipt. Actual collector queries should group histogram
counts/buckets by service, operation and bounded error/status only; aggregate
within a declared window and show missing/unsampled evidence explicitly.
Never add a case identifier as a query dimension.

### Agent 365 adoption gates

An enterprise proposal can assess Agent 365 inventory, identity/lifecycle and
Defender/Purview oversight after existing domain governance is preserved.
The [developer documentation](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/)
and linked observability requirements were checked 2026-11-16. Mandatory relevant
payload/identity fields conflict with this content-free layer; supported
redaction, feature parity and ingestion/schema behavior remain unresolved.
Also require tenant/license eligibility, named accountable roles, privacy and
retention approval, permitted network/identity scope and an authorized synthetic
receipt. A vendor service is not proof of consent, legal compliance, safe
autonomy or a meaningful explanation. No adoption, purchase or live activation
is authorized here.

## Common Response and Recovery

On any alert, the appointed operator records UTC detection/window, resource and
release, alert status, accountable owner, scope and a restricted evidence
reference. Confirm signal freshness and access before interpreting counts.
Missing telemetry means Insufficient, not zero failure. Distinguish a fired,
resolved, disabled or never-evaluated rule from a healthy service.

Triage with aggregate metrics and deployment/execution status first. Keep
payloads, credentials, raw readings, device/resident identities, chat, source
text and sensitive reasons out of diagnostic exports and notifications. Use the
existing restricted audit/evidence surfaces when justified, not pasted logs.

Preserve manual case work, resident choice/consent and independent emergency,
hazard and statutory response. A platform alert cannot approve a proposal,
diagnose a hazard, move an investment rank or restart a suspended AI task.
Recovery needs the specific evidence below plus operator verification that the
signal recovered, missed/duplicate work was reconciled and notification reached
the appointed owner. Do not infer this from alert auto-resolution.

## Existing Alerts

Source names use `prefix` for workload/environment and `applicationPrefix` for
the optional separate demo generation; they are not observed deployed IDs.
Existing thresholds below are literal source behavior.

### Foundry client errors

Anchor: `foundry-client-errors`. `alert-${prefix}-foundry-throttle` in
[main.bicep](./main.bicep) counts `ClientErrors` Total >20 over 15 minutes,
evaluated every five minutes, severity 2. Despite its name, it is not proven to
select only throttling/429.
Proposed owner: Digital service owner. Triage: inspect aggregate response codes,
quota, permissions and endpoint/deployment health, not prompts. Response:
retain the bounded workflow-only path; do not raise quota/limits or call a
second model without approval. Recovery: classified root cause, successful
authorized bounded check and preserved finite allowance/expiry.

### SQL CPU

Anchor: `sql-cpu`. `alert-${prefix}-sql-cpu`: `cpu_percent` Average >85 over
15 minutes, every five minutes, severity 3. Proposed owner: Digital service
owner. Triage: aggregate load, blocking and cold-start timing, without exporting
SQL text/parameters or rows. Response: preserve manual work and investigate
bounded concurrency; no schema/capacity changes or disabling audit controls.
Recovery: CPU and latency observations in the same window and reconciliation
of failed writes/retries before resumed work.

### SQL DTU

Anchor: `sql-dtu`. `alert-${prefix}-sql-dtu`: `dtu_consumption_percent` Average >80
over 15 minutes, every five minutes, severity 3; authored only when `sqlTier` is
`dtu` (the metric is absent on vCore tiers). Proposed owner: Digital service owner.
Demo observation 2026-11-22: hourly maxima 82 to 92 percent, hourly averages 15.7
to 20.9 percent on Standard capacity 100, so Average avoids alerting on single spikes.
Triage: `dtu_consumption_percent`, `dtu_used` and `dtu_limit` for the window, then
concurrent load; no SQL text, parameters or rows exported. Response: preserve manual
work; any tier change is a separately approved release action. Recovery: DTU back
under threshold and failed writes reconciled. Metric query (Portal Metrics or
`az monitor metrics list --metric dtu_consumption_percent --aggregation Average Maximum`).

### API errors

Anchor: `api-errors`. `alert-${applicationPrefix}-api-5xx`: Requests Total >5
with `statusCodeCategory=5xx` over five minutes, every minute, severity 2; only
authored when applications deploy. Proposed owner: Digital service owner.
Triage: revision/readiness and dependency metrics, distinguish authentication
denials from 5xx. Response: expose owned manual routes; rollback only through
separately approved release control, never bypass authentication. Recovery:
authorized health/role checks and aggregate request/error evidence, including
sample counts. No production availability claim from request success.

### API restarts

Anchor: `api-restarts`. `alert-${applicationPrefix}-api-restarts`: RestartCount
Total >3 over 15 minutes, every five minutes, severity 3; applications conditional.
Proposed owner: Digital service owner. Triage: revision events, resource limits
and dependency failure without console-content dumps. Response: contain repeated
dispatch/retry and retain manual work; no blind restart loop. Recovery:
stable revision plus durable audit/queue reconciliation and no duplicate effect.

### Ledger digest mismatch

Anchor: `ledger-digest-mismatch`. `alert-${applicationPrefix}-ledger-digest-mismatch`:
console `LEDGER_DIGEST_ALERT` matches >0 over one hour, hourly evaluation,
severity 1; background workloads conditional. Its description mentions failed
jobs but its query matches the marker only; the candidate job alert below is a
separate check. Proposed owner: Digital service owner, with Compliance/Legal for
integrity/retention decisions. Triage: verify job/version, restricted chain and
remote anchor evidence. Response: stop affected reliance, preserve all digests
and audit records; never republish over a disputed anchor, delete evidence or
change retention/irreversible lock. Recovery: reconciled mismatch, independent
verification and competent human disposition; not a new successful job alone.

### Ledger verify missing

Anchor: `ledger-verify-missing`. `alert-${applicationPrefix}-ledger-verify-missing`:
fewer than one `LEDGER_DIGEST_OK` console match in 26 hours, hourly evaluation,
severity 1. `overrideQueryTimeRange=PT48H` extends the outer query range beyond
the one-day evaluation window. Triage: distinguish missed schedule, failed
execution, absent logs and table/job-name mismatch from an actual integrity
failure. Proposed owner: Digital service owner. Response: record verification
as Unknown and preserve evidence; do not mark the chain verified. Recovery:
fresh authorized verification against correct immutable remote anchors and
notification proof. JobName prefix/schema and actual hosted operation remain
unverified; see [digest acceptance](../docs/adrs/0002-pilot-readiness-architecture.md#2-blob-storage-for-documents-and-ledger-digests).

### Vault expiry

Anchor: `vault-expiry`. `alert-${vaultName}-secret-expiry` in
[keyvault.bicep](./modules/keyvault.bicep): AzureDiagnostics matches
`SecretNearExpiryEventGridNotification` or `SecretExpiredEventGridNotification`
>0 over one day, hourly evaluation, severity 2. Proposed owner: Digital service
owner. Triage: confirm actual event availability/collection and expiring binding
metadata; this source query is not proof those events arrive. Response: follow
[Key Vault lifecycle](./README.md#key-vault-secret-lifecycle), never print values
or copy a webhook. Recovery: separately approved rotation, binding validation and
fresh expiry metadata; absence of this log does not prove a valid credential.

### Vault denied

Anchor: `vault-denied`. `alert-${vaultName}-denied-access`: AzureDiagnostics
401/403 matches >4 over one hour, every 15 minutes, severity 3. Proposed owner:
Digital service owner. Triage: aggregate failure source and current role/scope
metadata under access review. Response: no blanket access grant, public network
opt-out or authentication bypass. Recovery: least-privilege authorized operation,
audited role disposition and successful notification.

## Budget Notifications

### LA ingestion

Anchor: `la-ingestion`. `alert-${prefix}-la-ingestion`: billable Log Analytics
ingestion over 24 hours above `ingestionWarningGbPerDay` (default 5 GB); email
and webhook through the operations action group. Proposed owner: Digital service
owner. Triage: `Usage | where IsBillable | summarize sum(Quantity) / 1024 by
DataType`, then find the producer (SQL audit rows in `AzureDiagnostics`,
`AppDependencies`, console logs). Response: remove the noisy source or lower its
audit scope; do not set a workspace daily cap and do not shorten AI evidence
tables. Recovery: a later 24 hour window below the level. This is a warning, not a
cap, and it does not stop ingestion of AI audit records.

### Budget actual80

Anchor: `budget-actual80`. `budget-${prefix}:actual80`: monthly resource-group
actual cost >80 percent of `monthlyBudget`; email notification to `alertEmail`.
Proposed owner: Finance budget owner, with Digital. Triage: same month/scope/
currency billing record, lag, commitments and unallocated consumption. Response:
record remaining liability as Unknown until reconciled; Finance decides any
spending change. Do not stop hazard/manual routes or delete resources.
Recovery: approved spending disposition and retained billing/notification
evidence. This notification is not a hard cap or AI dispatch control.

### Budget forecast100

Anchor: `budget-forecast100`. `budget-${prefix}:forecast100`: monthly forecast
>100 percent. Proposed owner: Finance budget owner. Triage and response as
[actual80](#budget-actual80), distinguish forecast from actual, preserve
uncertainty. Recovery: reviewed forecast/commitment changes and recorded
Finance disposition, not a forecast silently treated as an invoice.

### IoT budget actual80

Anchor: `iot-budget-actual80`. `budget-${iotHubName}:actual80` in
[iothub.bicep](./modules/iothub.bicep): actual >80 percent of the filtered
IoT transport allocation (hub, dedicated Event Hub namespace and their two
private endpoints). Proposed owner: Finance budget owner, with Digital.
Triage: reconcile only those resource costs and the overall group budget.
Response/recovery as [actual80](#budget-actual80); this is a subset allocation,
not additive headroom or a second overall hard cap.

### IoT budget forecast100

Anchor: `iot-budget-forecast100`. Same filtered allocation, forecast >100
percent. Proposed owner: Finance budget owner. Use
[forecast100](#budget-forecast100), preserving subset/overall reconciliation.
Recovery requires retained forecast record and Finance disposition.

## New Disabled Job Candidates

Each `alert-${jobName}-failed` checks `Microsoft.App/jobs` `Executions`,
dimension `state=Failed`, Total >0 over 15 minutes, every five minutes,
severity 2. This is a proposed failure-presence filter, not an exact count of
distinct executions. Provider dimension values and signal behavior need
verification before activation. Only authored background jobs receive candidates;
environment-only/API-only paths have none.

### Job orchestrator

Normal `job-${applicationPrefix}-orchestrator`, demo suffix `orch`.
Proposed owner: Digital service owner. Triage: execution metadata, release,
dependency status and ownership of delayed work. Response: contain bounded
retries and use manual scheduling; never reinterpret an expired authority.
Recovery: known execution outcome and idempotent reconciliation of missed work.

### Job ledger

Normal suffix `ledger-verify`, demo `audit`. Proposed owner: Digital service
owner. Triage: failed execution independently of console markers. Response:
mark verification Unknown and follow [digest mismatch](#ledger-digest-mismatch);
do not publish a replacement anchor. Recovery: successful restricted integrity
verification and retained failure disposition, not just metric resolution.

### Job import

Normal suffix `import`, demo `load`. Proposed owner: Digital service owner,
with Data and Performance. Triage: event-triggered execution/queue metadata,
schema/release and count reconciliation; no raw import content. Response: hold
affected batch, preserve poison evidence and manual correction path. Never empty
or bulk replay a queue. Recovery: owned per-batch disposition and idempotent
retry under separate approval.

### Job auth

Normal suffix `auth-renewal`, demo `auth`; only with token storage and background
workloads. The ranking jobs (`rank`, `rank-publish`) currently resolve to this
anchor in the alert description; see [job ranking](#job-rank). Proposed
owner: Digital service owner. Triage: expiry/binding and
execution metadata without fetching SAS or tokens. Response: follow
[Key Vault lifecycle](./README.md#key-vault-secret-lifecycle) and preserve
authentication, no logon bypass. Recovery: approved renewal and binding/expiry
verification; do not print or manually paste credentials.

### Job rank

Normal suffix `rank-publish`, demo `rank`; only when `enableRankingArchiveBlob`
and background workloads are enabled. Proposed owner: Digital service owner,
with Asset Strategy and Data and Performance. Triage: archive publication
execution metadata, immutable blob container retention policy and snapshot
digest without exporting property-level ranking rows into diagnostic logs.
Response: hold automated archive publication, preserve the prior immutable
ranking snapshot and human investment-committee approval boundary; never overwrite
or weaken blob immutability to clear a failed run. Recovery: verified archive
container policy, reconciled snapshot digest and authorized idempotent rerun.

## New Disabled IoT Candidates

Each rule is independent, `alert-${prefix}-${suffix}`, Total >0 over
15 minutes, every five minutes, severity 2, scoped to the existing hub with no
device dimensions. Proposed owner: Digital service owner; Data and Performance
and the sensor control owner handle data-quality/consent handoffs. No-traffic,
missing consumer append, freshness or consent acceptance is established by these
transport counters. Routing bootstrap stays Insufficient, not healthy.

### IoT ingress throttle

Suffix `iot-ingress-throttle`, metric `d2c.telemetry.ingress.sendThrottle`.
Triage: aggregate attempted/successful ingress and configured quota. Response:
bound retries, preserve consent/manual reporting and do not increase SKU or
enable routing without approval. Recovery: same-window transport reconciliation
and downstream append evidence; counters alone do not prove complete ingestion.

### IoT routing dropped

Suffix `iot-routing-dropped`, metric `d2c.telemetry.egress.dropped`.
Triage: dead endpoint, keyless role propagation and endpoint/network status.
Response: preserve owned gap evidence and manual condition review; no public
endpoint or credential fallback. Recovery: approved endpoint repair and
end-to-end count/idempotency reconciliation without exposing readings.

### IoT routing invalid

Suffix `iot-routing-invalid`, metric `d2c.telemetry.egress.invalid`.
This is endpoint incompatibility, not consumer schema-validation evidence.
Triage: endpoint/routing configuration and supported transport. Response: hold
the affected route change; no payload logging or schema acceptance by AI.
Recovery: reviewed compatible routing and separately evidenced downstream DQ.

### IoT routing orphaned

Suffix `iot-routing-orphaned`, metric `d2c.telemetry.egress.orphaned`.
Triage: unmatched/disabled routes, including deliberately disabled bootstrap
fallback. Response: keep route activation separately approved, reconcile gaps;
do not enable blanket routing to clear an alert. Recovery: approved routing
contract plus exact window/source/destination reconciliation.

## New Disabled Queue and AI Candidates

Two scheduled-query rules in [operationalMonitoring.bicep](./modules/operationalMonitoring.bicep)
are disabled by default. Each needs three conditions: `enableCandidateMonitoringAlerts`,
a nonempty `monitoringApprovalReference`, and its own switch
(`enablePoisonQueueAlertCandidate` or `enableAiLimitAlertCandidate`). Each runs
every 15 minutes over a 15 minute window at severity 2 and notifies the existing
Action Group. A no-result query is not proof of a healthy queue or of held limits.

### Agent tasks poison

Rule `alert-${prefix}-agent-tasks-poison` counts successful `PutMessage` rows in
`StorageQueueLogs` for the `agent-tasks-poison` queue on this storage account.
The queue diagnostic setting now uses the resource-specific (`Dedicated`)
destination so that table exists; this moves queue audit rows out of
`AzureDiagnostics`, and no existing alert reads them. The `ObjectKey` and
`PutMessage` field values are unverified against a deployed workspace and need a
synthetic arrival drill before activation. Proposed owner: Digital service owner,
with competent task owner, appointment pending. Triage under separate
authorization: inspect aggregate queue properties only; avoid peek/export of
message bodies. Response: contain affected dispatch and record restricted
task/version evidence; never purge/replay blindly. Recovery: owner-disposed failed
items, authorized idempotent retry and reconciled queue counts without duplicate
decisions. The rule detects arrival, not queue depth or oldest age.

### AI limits

Rule `alert-${prefix}-ai-limits` fires on the console marker `AI_LIMIT_BREACH`
written by the assistant consumption ledger whenever it records an owned hold
(call, token or money budget, authority expiry or expiring, unknown price or
liability). The marker carries only a closed reason and route, no owner,
identifiers or content. A sibling `AI_USAGE` marker (capability, month, calls,
tokens, usage known or unknown, outcome) feeds the workbook. Both are
non-authoritative console signals and can include work that a caller's outer
transaction later rolls back; the ledger and the Azure billing record stay the
sources. Proposed owner: competent task owner and Digital service owner; Finance
owns budget/price approval; appointments and OD-51 limits are pending.
Response: use the existing runtime disable/manual path when authority, usage,
price or liability is unknown; no extra inference or raised limits. The alert
suspends nothing and approves nothing. Hazard work continues independently.
Recovery: owner-approved finite limits, dated versioned price and billing record,
per-request termination, delivered notification and expiry checks. OD-51 remains
open; no invented price, tolerance, budget or appointee.

#### AI limit calls

Anchor: `ai-limit-calls`. Marker reasons `call-budget-limit`,
`request-call-limit`, `request-depth-limit` and `duplicate-attempt`. Accountable role: competent task owner, with Digital
service owner; appointment pending. Response and recovery as [AI limits](#ai-limits);
do not raise the call allowance without owner approval.

#### AI limit tokens

Anchor: `ai-limit-tokens`. Marker reason `token-budget-limit`. Accountable role:
competent task owner, with Digital service owner; appointment pending. Response
and recovery as [AI limits](#ai-limits); do not raise the token allowance
without owner approval.

#### AI limit budget

Anchor: `ai-limit-budget`. Marker reasons `money-budget-limit`, `price-unknown`,
`liability-unknown`, `liability-overrun`, `alert-unowned` and the `budget-currency-*`
holds. `alert-unowned` means a non-synthetic price is in force but the authority
lacks a named alert or alert owner, or a budget lacks calls, tokens or an amount,
so the ledger holds the call. Accountable role: Finance budget owner, with the
competent task owner; appointment pending. Response and recovery as
[AI limits](#ai-limits); keep the runtime disable/manual path, do not name an
owner or add a budget on anyone's behalf, and leave the authority for the
approved owner to complete. No invented price or budget, and OD-51 stays open.

#### AI limit expiry

Anchor: `ai-limit-expiry`. Marker reasons `authority-expired`,
`authority-expiring` and `authority-unknown`. Accountable role: competent task
owner, with Digital service owner; appointment pending. Response and recovery
as [AI limits](#ai-limits); never reinterpret an expired authority.

## Explicit Missing-Signal Procedures

These are not installed alerts. Appointments, signal production and safe
notification drills remain required. Do not substitute service-wide queue depth
for either poison queue or infer a zero from no samples.

### Import jobs poison

Queue `import-jobs-poison`. Proposed owner: Digital service owner, with Data and
Performance. No producer writes to this queue in source, so an arrival alert would never
fire; add one only with a producer. Audit-category storage diagnostics do not
establish successful enqueue monitoring. Triage: aggregate queue/batch
status only. Response: hold affected import and retain manual correction.
Recovery: batch/schema disposition, controlled retry and count reconciliation.

### RAI harm

Proposed monitoring owner: competent task owner; incident owner: named Safety/
Assurance appointee with Digital support, appointment pending. Gaps: task/release
indicators, denominators/windows, approved thresholds, durable repeated-event
reconciliation, automated owned-incident routing and actual drill evidence.
Use [existing incident controls](../src/api/README.md#incident-and-restart-contract-221)
and protected SQL audit/report surfaces. Include unsupported claims, critical
misses, stale review attempts, challenges, cohort errors and complete preparation,
review, correction and re-review effort as applicable, not approval rate as
safety. Missing samples/approvals/thresholds mean Insufficient/Blocked.

Response: record owned task/version incident through the existing authorized
suspension path; block new dispatch/reliance, preserve manual/emergency routes.
An infrastructure notification does not perform that suspension. Disabled tasks
still need visible monitoring ownership/manual-route status. Recovery: qualified
corrective tests and distinct authorized human restart approval; current actual
restart remains held as documented in #221. Constructed thresholds/fixtures are
synthetic offline tests only, never actual human authorization.

### Job live receiver

Anchor: `job-live-receiver`. `alert-job-live-receiver-failed`, created by
`infra/live-receiver-job.bicep` by default on the demo action group `ag-cutover-test-ops` (override with
`failureAlertActionGroupId`; an empty `failureAlertActionGroupName` with no id creates no rule):
`Microsoft.App/jobs` `Executions` Total >0 with `state=Failed` over 15 minutes,
every five minutes, severity 2. Proposed owner: Digital service owner. Demo
observation 2026-11-22: 61 Failed of 107 recorded executions and no alert before
this rule. Triage: `az containerapp job execution list` status and start time, then
platform events; no console-content dumps. Response: the receiver is a telemetry
reader, so keep manual routes and do not replay without audit. Recovery: next
scheduled execution Succeeded.

### Job live simulator

Anchor: `job-live-simulator`. `alert-job-live-simulator-failed`, created by
`infra/live-simulator-job.bicep` by default on the demo action group `ag-cutover-test-ops` (override with
`failureAlertActionGroupId`; an empty `failureAlertActionGroupName` with no id creates no rule):
`Microsoft.App/jobs` `Executions` Total >0 with `state=Failed` over 15 minutes,
every five minutes, severity 2. Proposed owner: Digital service owner (actual
appointment pending). Triage: `az containerapp job execution list` status and
start time, then platform events; no console-content dumps. Response: the
simulator only publishes synthetic device messages, so pause the schedule and keep
manual routes; do not replay without audit. Recovery: next scheduled execution
Succeeded.

Stale sensor readings while the job shows Succeeded (issue 2951, 2026-12-06): the
slot line `slot=... sent=0 failed=N` with `codes=DEVICE-CERT-EXPIRED=N` means the
14 day device X.509 certificates ran out. Older images (before #2907) exit 0 even
when nothing was sent, so the failed-execution alert stays silent; an image built
from current source exits 5 and the alert fires. Recovery is an owner step: reissue
and re-register the device certificates, update the job secrets, rebuild the image
by digest, then confirm `sent` is above 0 for one slot. Reissue before day 14.

### Job execution health

Anchor: `job-execution-health`. Workbook tile `job-execution-health` in
`infra/monitoring-workbook.json` reads `ContainerAppSystemLogs` per `JobName`:
`Starts` (`SuccessfulCreate`), `CompletedRuns` (`Completed`) and `FailureEvents`
(`BackoffLimitExceeded` or a pod log of a failed container). It is a view, not an
alert, and not an SLO. `ContainerTerminated` is always a Warning, even at exit
code 0, so it is never counted. One failed run emits two failure events, so the
count can exceed failed executions; no rows reads Insufficient, never healthy.
Proposed owner: Digital service owner (actual appointment pending). Demo
observation 2026-11-29: 46 jobs in 7 days, `job-live-receiver` 354 starts, 331
completions, 42 failure events. Triage: `az containerapp job execution list` status
and start time for the named job, then platform events; no console-content dumps.
Response and recovery as in the per-job entry above.

### Job failure events

Anchor: `job-failure-events`. Rule `alert-${prefix}-job-failure-events` in
[operationalMonitoring.bicep](./modules/operationalMonitoring.bicep) counts
`ContainerAppSystemLogs` failure events (`BackoffLimitExceeded` or a pod log of a
failed container) for any job in the workspace that has no per-job rule. Jobs
with their own rule (the module job list plus the live receiver and simulator)
are excluded so one failure does not page twice. It runs every 15 minutes over a
15 minute window at severity 2, notifies the existing Action Group and is
disabled unless `enableCandidateMonitoringAlerts` and a nonempty
`monitoringApprovalReference` are set. One failed run emits two events; no result
is not proof that jobs ran or succeeded. Proposed owner: Digital service owner
(actual appointment pending). Demo observation 2026-11-29: the query returned
failure events for five jobs from other resource groups in 7 days, for example
`job-184-bodyscan` with 4. Triage: `az containerapp job execution list` for the
named job, then platform events; no console-content dumps. Response: contain the
affected job schedule under the owner's direction. Recovery: owner-disposed
failure and a clean next execution.

### App replica health

Anchor: `app-replica-health`. Workbook tile `app-replica-health` in
`infra/monitoring-workbook.json` reads `ContainerAppSystemLogs` for apps (no
`JobName`): `Starts` (`ContainerStarted`), `ProbeFailures` (`ProbeFailed`) and
`Terminations` (`ContainerTerminated`) per `ContainerAppName`. It is a replica
event proxy shown beside the availability-test tile, which has no rows while no
availability tests exist; it is not an availability test, a request success rate
or an SLO. No rows reads Insufficient, never healthy. Proposed owner: Digital
service owner (actual appointment pending). Demo observation 2026-11-29 over 7
days: `ca-cutover-test-demo-api` 344 starts, 8679 probe failures, 37
terminations; `ca-resident-demo` 39 starts, 95 probe failures. The probe-failure
volume is unexplained and needs an owner review before any availability claim.
Triage: `az containerapp revision list` and replica status, then platform events.

### API 5xx query

The 5xx rule is the metric alert in the API errors entry. The same view as a query:
`az monitor metrics list --metric Requests --filter "statusCodeCategory eq '5xx'" --aggregation Total`.
In Application Insights: `AppRequests | where Success == false and ResultCode startswith "5" | summarize count() by bin(TimeGenerated, 5m)`.

## Executable Coverage Check

[monitoring_coverage.py](../src/core/src/zava_forward/core/monitoring_coverage.py)
holds the alert register (status installed, disabled candidate or gap, proposed
owner role, runbook anchor). Its test fails when an entry lacks a heading in this
file or its Bicep marker, or when poison queue, AI limit and harm gaps are
presented as installed. The same module evaluates harm and AI-limit indicators as
Insufficient, Blocked, within threshold or breach, never green; constructed
thresholds are offline only and a live threshold needs a named human approver.
A breach reports an incident owner but does not suspend a task. `evaluate_ai_limits`
applies the same rule to one capability/period against finite call, token, cost and
expiry limits: cost without a named price source is Unknown, absent usage is
Insufficient, a breach names the owner and the `ai-limits` runbook entry, and it
holds no suspension authority. `reconcile_events` counts distinct event IDs in a
half-open window so replays after a restart do not double count. Both are pure
offline checks with constructed fixtures; no producer, alert or live limit exists.
`check_monitoring_declaration` checks one task or serving release declaration for
the six harm indicators, denominators, windows, thresholds, named monitoring and
incident owners and a response. It reports Blocked with the missing items, or
Declared (never approved or green), and it exposes ownership and manual-route status
for a disabled task. Source declarations with offline-constructed thresholds and
role-level owner proposals are recorded across all 13 registered AI tasks in
[ai_registry.py](../src/core/src/zava_forward/core/ai_registry.py) and enforced on
serving release contracts in
[rai_release.py](../src/core/src/zava_forward/core/rai_release.py); live serving
remains Blocked until named human threshold and owner approvals (OD-51) are recorded.
It also provides
an allowlist sanitiser for aggregate diagnostic events. Separately,
[diagnostic_logging.py](../src/core/src/zava_forward/core/diagnostic_logging.py)
makes every Python log record fail closed (see the privacy boundary below), and the
register test requires each alert to name an owner role and a runbook heading.

## Workbook and Privacy Boundary

[monitoring-workbook.json](./monitoring-workbook.json) is packaged as a shared
workbook by Bicep, scoped to the existing workspace/Application Insights.
`operationsWorkbookId` identifies the authored resource; no deployment or portal
rendering is established here. Its request/error/p95 and availability-test tables
report sample denominators, window and as-of UTC; absent/empty tables produce
Insufficient and null measurements. Query/access/schema failures are Blocked
and must not be interpreted as clean data. Invalid sample counts are visible.
Instrumented/sampled request durations are not end-to-end scenario p95, and
availability-test success is not a production availability SLO.

Configured budget is shown separately from Unknown actual/forecast spend.
AI capability/period usage, price and metered-to-billing variance are explicitly
not connected, Unknown/unreconciled. This does not satisfy the cost/dashboard or
tokenomics dashboard acceptance criterion. Finance must compare matching period,
scope and currency, retaining the Azure billing record as financial source.
Token cost alone is not Total Cost of AI or value above a quality floor.

The workbook also holds a cost-against-budget table (configured budget beside
Unknown Azure actual/forecast and Unreconciled variance), metered AI usage by
capability and month beside the Azure cost record column and unreconciled
variance, and AI limit holds by reason. The usage and hold panels read the
non-authoritative `AI_USAGE` and `AI_LIMIT_BREACH` console markers and show
Insufficient, never zero, when they are absent.

### AI usage saved query

Anchor: `ai-usage-saved-query`. `operationalMonitoring.bicep` also authors the
workspace saved search `zava-ai-usage-by-capability-and-period`, which shows
metered AI calls and tokens by capability and period beside an Azure cost record
column and `Unreconciled, not zero` variance. Accountable role: Finance for
the variance and price, Digital service owner for the query; appointment
pending. It reads the non-authoritative `AI_USAGE` console marker, returns no
rows rather than zero when the marker is absent, and does not reconcile billing.
Deployment to Azure remains an owner-authorised action.

Application log lines are now redacted in the process before they reach the
console: every service entrypoint installs
[diagnostic_logging.py](../src/core/src/zava_forward/core/diagnostic_logging.py),
which patches `Logger.makeRecord` so `extra` fields, exception messages and stack
text are dropped, query strings are removed, string arguments survive only as short
token-like values (anything with an email, address or token pattern is withheld),
payload-like `key=value` pairs (prompt, message, content, chat, reading, body,
text, answer, completion, question) are redacted, and a redaction failure withholds
the line. `print` output is not logging and is unchanged, so the ledger markers
still work. This reduces console exposure; it does not prove the platform
categories below are personal-data-free.

New candidates consume platform metrics, or the closed console markers above; no
new diagnostic categories or raw-content exporter is enabled. Existing IoT
diagnostics are metrics-only. However, existing Container Apps `allLogs`,
Foundry/SQL/Key Vault/storage audit collection and application instrumentation
are not proven personal-data-free. Storage/Insights schemas can include
identity/IP/URI fields. Workbook projections do not redact ingested records.
The privacy criterion needs DPO/Compliance approval and restricted evidence
retention/access review in addition to the source-side redaction. Do not enable content tracing, prompt/
completion capture, raw readings/chat or raw exception/source text to make a
dashboard populate. Existing collection settings are not silently changed here.

## Demo Routing Decision

Owner decision `bicep_146_routing = keep_console_alerts_for_demo` (2026-11-13):
the demo keeps the existing Container Apps environment `allLogs` diagnostic
setting (`modules/containerapps.bicep:93-101`) so the source configuration of
the two severity-1 console-based ledger alerts (`main.bicep:587-640`, query
table `ContainerAppConsoleLogs`) is preserved. Deployed signal operation is not
proven; see [Ledger verify missing](#ledger-verify-missing). Candidate commit
`9c2a59f6` (explicit diagnostic categories with an
`exportContainerConsoleLogs` opt-in) stays unmerged and is deferred to
production.

Verified against `origin/main` 96da501c1 on 2026-11-13:
`infra/tests/test_bicep_policy.py` ran 61 tests, all passing, and `az bicep build` (Bicep CLI 0.48.1)
reported no errors for every `infra/*.bicep` and `infra/modules/*.bicep` file. Local source
checks only: no deployment, cloud read, Portal rendering or privacy acceptance.

| Criterion | Source proof | Status |
| --- | --- | --- |
| AC1 alerts for job failures, poison queue, ledger digest, IoT ingestion | Ledger: `main.bicep` ledger rules, markers `digest_blob.py:23-24`, test `test_bicep_policy.py`. Job, IoT and agent-tasks poison candidates in `modules/operationalMonitoring.bicep`, default disabled. `import-jobs-poison`: no producer in source, gap in [Explicit Missing-Signal Procedures](#explicit-missing-signal-procedures) | Source authored; candidates disabled, signal drills and import poison producer outstanding |
| AC2 dashboard for availability, errors, latency, cost against budget | `modules/operationalMonitoring.bicep` workbook, `monitoring-workbook.json` request, availability and cost-vs-budget panels | Source authored; actual cost Unknown, rendering unproved |
| AC3 each alert has a runbook entry with an owner | Entries in this file with proposed owner roles; `infra/tests/test_monitoring_alerts.py` and the register test check every candidate | Source authored; owners proposed not appointed |
| AC4 diagnostic logs exclude personal data, raw readings, chat content | Process-wide log redaction (`diagnostic_logging.py`); `modules/containerapps.bicep:93-101` still exports `allLogs` including console output | Application lines redacted in source; platform categories and DPO approval outstanding |
| AC5 budget notification documented as a notification, not a hard cap | `main.bicep:24`, `main.bicep:667-692`, `monitoring-workbook.json:67` | Documented in source; delivery untested |

Deferred to production: merge or rework of `9c2a59f6` once a non-console ledger
signal exists, Action Group delivery verification and approved activation of
the candidate alerts (source already references the Action Group at
`modules/operationalMonitoring.bicep:51,80`), a poison-queue signal producer,
billing reconciliation and DPO/Compliance approval of diagnostic collection.

## Issue Evidence and Gap Matrix

All rows remain unproven as whole-issue acceptance; source authoring is narrower.
B/R/T IDs below label the issue's criteria positionally, not new requirements.

| Criterion | Authored evidence | Remaining evidence or human decision |
| --- | --- | --- |
| B1 job/poison/ledger/IoT alerts | Disabled job/IoT candidates; agent-tasks poison arrival candidate; existing ledger rules, 26h correction; import poison gap | Verified `StorageQueueLogs` signal and drill, an import poison producer, owned notification drill; #110/#115 actual acceptance |
| B2 availability/errors/latency/cost vs budget dashboard | Workbook aggregate query sources, cost-vs-budget table with Unknown actual and Unreconciled variance | Actual instrumentation/tests, KQL/portal execution and financial cost feed/reconciliation |
| B3 each alert runbook with owner | All eight existing rules/four budget notices and eleven candidates catalogued; proposed roles; each rule description names its proposed owner and links its anchor, test-enforced | Named actual primary/backup appointments and response/escalation limits |
| B4 diagnostic exclusion | Fail-closed redaction of every application log record, canary tests, no new log categories, metrics-only IoT | Platform diagnostic categories (Container Apps `allLogs`, SQL, Key Vault, storage) and DPO/privacy approval |
| R1 indicators/denominators/window/thresholds/owners/response | RAI procedure, blocked workbook panel and per-task/serving-release `monitoring_declaration` contracts across all 13 registered AI tasks | Named actual human owner/threshold approvals (OD-51) and live telemetry producers |
| R2 unsupported claims/critical misses/stale review/challenges/cohort errors/effort | Explicit 6-indicator task/release declarations including 4-stage `review_effort` (`approval_rate_is_safety=False`) | Live producer coverage and operational review-effort capture |
| R3 missing samples/usage/approvals/thresholds not green | Typed empty query sources, null measurements, static Blocked/Unknown panels | Actual query/error/serving behavior; approved sufficiency and threshold evidence |
| R4 seeded harm/breach creates incident and suspension | Existing authorized incident path documented | Owned signal-to-incident integration and actual accepted drill; no suspension from metric alert |
| R5 restart reconciliation and disabled-task ownership/manual routes | Required response/recovery, blocked panel and an offline replay-safe window counter | Durable windows/denominators/repeated-event runtime coverage and appointment evidence |
| R6 no raw prompts/source/sensitive reasons/tokens/identities | No new content logging; protected audit separation documented | Source-level exclusion/retention/access tests on existing telemetry |
| R7 offline constructed vs named-human live thresholds | Disabled candidates labelled proposed, approval-reference boundary and executable live named-human threshold guard rejecting constructed/system/agent/fictional sign-offs | Named actual human approvals (OD-51), not a nonempty string or fixture |
| R8 existing audit/report/UI, no new platform/future-IoT dependency | Reuse existing Azure Monitor and SQL audit/continuity paths; IoT rules independent | Actual runtime/report integration without adding a separate platform |
| T1 calls/tokens/budget/expiry breach alerts owned/runbook | Disabled `ai-limits` candidate on the ledger `AI_LIMIT_BREACH` marker, owner and runbook link in the rule description; offline limit evaluator | OD-51 owners/limits, activation approval, delivered notification drill |
| T2 capability/period usage beside Azure cost/variance | Workbook usage-by-capability-and-month panel from `AI_USAGE`, Azure cost record column and Unreconciled variance | Same-period billing feed, dated price and approved tolerance; console marker is non-authoritative |
| T3 budget80 actual/100 forecast notification not cap | Budget runbooks, workbook and corrected parameter description | Source semantics documented; delivery/receipt not tested |

Linked requirements: [ADR 0001 operational targets](../docs/adrs/0001-azure-architecture.md#operational-targets-and-cost-model),
[PRD observability/RAI/tokenomics](../docs/prds/zava-forward-retrofit-programme-demonstrator.md#observability-and-slo-measurement-method),
[BRD OD-51 and NFR-012/FR-052](../docs/brds/agentic-retrofit-programme-brd.md),
[AI tokenomics evidence](../docs/reference/resources/ai-tokenomics.md).

## Source Validation and Activation Checklist

Local source checks: strict Bicep build, existing infrastructure regression tests,
compiled optional-job/name/activation assertions and workbook JSON/schema/source
review. These do not execute KQL, render Azure Portal, send notifications, test
deployed dimension values or establish SLOs/privacy/financial acceptance.

Before any later separately authorized activation, the appointed operator needs:

* Owner approval reference with actual primary/backup appointees, thresholds,
  windows, response/escalation and notification destinations.
* Current schema/dimension/resource-ID checks, missing/empty/invalid/error
  samples, synthetic failure injection and delivered/resolved notifications.
* Review of extra rule/query/retention cost against approved budget headroom.
* Source-side privacy exclusion and distinct protected evidence access/retention.
* For AI/harm: approved indicator/limit declarations and owned incident/suspend/
  manual-route drills with qualified human restart approval.
* Finance-approved billing/price/variance evidence before any monetary claim.

Official schema references retrieved 2026-10-27:
[job metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-app-jobs-metrics),
[IoT metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-metrics/microsoft-devices-iothubs-metrics),
[requests](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/apprequests),
[availability](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/appavailabilityresults),
[console logs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/containerappconsolelogs),
[queue logs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/storagequeuelogs).
