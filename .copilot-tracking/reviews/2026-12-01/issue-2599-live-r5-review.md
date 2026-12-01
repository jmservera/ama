# Review r5 (executed once)

Outcome: conformant with stated limits. Memo keys are per listing; case values keyed by capability and case, scope values by case; `detail()` uses a fresh memo so `test_batched_views_match_the_single_task_view` still passes. Finding 1 (later work): profile used 20 tasks, not 50; live re-measure needs a gated deploy. Finding 2: the full core discover summary line was not captured.
