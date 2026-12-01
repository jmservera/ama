# Research: issue 2600 live provisioning (2026-12-01)

Disposition: executed (live read-mostly probes on ca-cutover-test-demo-api revision --0000269, image e96ed4432, identical `src/` to this worktree HEAD). Planning Readiness: Ready.

## Findings

* Release records already exist live. `/api/assistants` registered_tasks show `priority` and `funding_draft` with release version `demo-2600-2026-11-30`; the briefing and read-document responses carry release ids of the same version. They were written before this loop by a route that is not in the repository (the repo builder writes `demo-<task>-v1`). Provenance is therefore unrecorded; no new records were written, because superseding valid records would add nothing.
* Admission passes: priority responses show `release_denied` false and a release id; all four tasks reached the model (priority usage 6168 tokens, funding_draft 704, briefing about 1400-1500, read_document 248).
* Allow AI suggestions still shows template output, for two different reasons:
  1. funding_draft, briefing and read_document: `late result quarantined after a suspension or restart`. Live `/api/continuity` holds an open all-scope suspension recorded 2026-11-18 ("Demo probe: negative test"). `ZF_DEMO_AI_SUSPENSION_OVERRIDE=owner-directed-2026-11-23` lifts the hold at dispatch (`continuity_suspension`), but `continuity_publish` computes `late` from `active(...)` without the override, so every model result is quarantined after being paid for. Defect in code, fixable without touching the suspension record.
  2. priority: `model output failed validation` (gpt-4.1-nano output rejected by the validator). Not a release problem; out of scope here, recorded as follow-up.
* Read with AI: a synthetic `demo-assessment-ZF-2025-0031.txt` (ai_derivative `synthetic_safe`, scan clean after pending) was uploaded to ZF-2025-0031 as Aadi (Programme Manager); read-doc reached the model (248 tokens, release 9c82...) and was quarantined for reason 1.
* Role decision: unchanged from 2026-11-30. The Programme Manager is not added to `briefing` or `read_document` in the registry. Evidence: briefing and read-doc nevertheless dispatched for the Programme Manager session in the demo (legacy tasks are admitted by release binding; the role gate in the store is STAFF_ROLES), so no registry widening is needed for the demo, and widening would revoke released records through `permission_version`. The second test account (`-2`) is not mapped to a staff role (`/api/me` 401), so no Coordinator session exists to test.
* Spans (log-cutover-test, last 30 min at 00:38 UTC): AppRequests 1510, AppDependencies 2081, role zava-forward-api; dependency names include `invoke_agent briefing` 14, `invoke_agent priority` 3, `invoke_agent funding-draft` 3, `invoke_agent read-document` 2, `chat` 21. Names are content-free.
* Deploy constraint: shipping a code fix to the live app needs a new image and revision. The brief forbids this worker from running the full gate, and the issue requires the full-tier gate before any Azure mutation, so no deploy is done here.

## Open points

* Provenance of the `demo-2600-2026-11-30` records (named approver and approval id) is not visible through the API.
* Priority validation failure needs its own investigation.
