# Details: issue #2312

Module is stdlib only. Outcomes: `pass`, `fail`. Result fields: `schema`, `manifest_digest`, `versions`, `threshold_results` (name, limit, actual, passed), `critical_error_results` (id, triggered, cases), `overall_pass`, `approval_status`. Digest is SHA-256 over canonical JSON (sorted keys). Tests: schema validation of the checked-in example, determinism, threshold and critical failure, version change invalidating result, rejection of approved status, no network imports.
