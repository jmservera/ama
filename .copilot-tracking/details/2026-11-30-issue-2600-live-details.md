# Details: issue 2600

Phase 1: builder. For task in priority, funding_draft, briefing, read_document: binding = `ai_registry.legacy_binding(task, ai, ai_registry.legacy_deployment(task, ai))`; body = registry-derived contract fields, `evidence_class` actual, serving_model = bound model_version, expiry at most 14 days, consumption 200 calls / 1,000,000 tokens, thresholds stamped with the named approver; call `assistant_release.record` with user role Retrofit Programme Manager and approver set containing only the named email. Refuse unattested model or empty endpoint.
Phase 2: tests as in the plan. Phase 3: docs.
Tier: FULL (src change); targeted checks only.
