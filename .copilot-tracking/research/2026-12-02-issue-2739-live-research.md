# Issue 2739 research

* Research disposition: executed. Planning Readiness: Ready.
* Primary evidence: [docs/reference/research/issue-2739-general-trace-2026-12-02.md](../../docs/reference/research/issue-2739-general-trace-2026-12-02.md)
* Root cause: `SpanLimits(max_attributes=16)` plus SDK oldest-first eviction removes agent identity keys on content-bearing chat spans. Secondary: `model_call("none")` downgrades a recorded generative kind.
* Issue 2739 has no acceptance checklist; the owner goal is used: query App Insights, find why, fix, verify live general and gap-check (model, tokens, agent id registered), add regression tests.
