# Issue 2715 details

* `src/core/src/zava_forward/core/telemetry.py`, `operation`: accept `provider` for `invoke_workflow`; when a known capability is given set `gen_ai.provider.name`.
* `src/core/tests/test_telemetry.py`: assert named invoke span carries `azure.ai.openai`, unnamed invoke span does not, and no content leaks.
* `infra/monitoring-runbooks.md`: one sentence in the attribution section.
* `docs/reference/research/issue-2715-foundry-monitor-2026-12-02.md`, README index, log.
