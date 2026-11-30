# Research: issue 2600 release records, role alignment, OTLP (2026-11-30)

Research disposition: executed. Planning Readiness: Ready.
Evidence note: docs/reference/research/issue-2600-release-records-live-2026-11-30.md

## Findings

* Admission is `assistant_release.assessment`; legacy tasks (priority, funding_draft, briefing, read_document) always run with `live=True` (`assistants.py` around line 2019). With `live=True`, `rai_release.missing_binding` requires `evidence_class == "actual"`, a named human approver, `approved_by`, `named_approval_id` (OQ-017), a serving model equal to the bound `model_version`, and named-human approved monitoring thresholds.
* A `constructed-fixture` record can therefore never satisfy live admission. Seeding one would still deny; making it pass would bypass or fake the control. The record body keeps its constructed-synthetic scope text.
* Deployed bound inputs (ca-cutover-test-demo-api rev 0000253, ready): AI_ENDPOINT aif-cutover-test-rzsrg, deployment `standard` for fast and strong, model `gpt-4.1-nano-2025-04-14`. `permission_version` is a digest of the task roles, so a role change invalidates any release.
* No API route records a release; `assistant_release.record` needs a Retrofit Programme Manager caller in an approver set. No named approval id for the demo exists in the repository.
* ZF_OTEL_EXPORTER=otlp with endpoint http://127.0.0.1:4318 and an `otel-collector` sidecar exist on the app. Spans in appi-cutover-test were not provable from this session (query rejected).

## Decision inputs

* Role: `reviewer` for all tasks is Retrofit Programme Manager; priority and funding_draft already include the PM as a drafter. Adding the PM to briefing and read_document widens permissions and changes `permission_version`.

## Planning Readiness

Ready: add a non-bypassing provisioning builder that routes through `assistant_release.record` and requires a named human approver and approval id; do not run it live without them.
