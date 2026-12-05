# Details: issue 2871

* Sampler: `class _RoutineRoot(Sampler)`; `should_sample` returns `TraceIdRatioBased(routine)` for attribute `zf.routine` else `TraceIdRatioBased(global)`; wrapped in `ParentBased(root=...)`.
* Routine roots: `reference.read`, `db.transaction`, `http.server` GET/HEAD with path outside `/api/chat`, `/api/assistants`, `/api/ai`, `/api/briefing`, `/demo/assistant`.
* Config: `ZF_OTEL_ROUTINE_SAMPLE_RATIO` float in [0,1], invalid value raises the existing generic config error; `Configuration.routine_sample_ratio` default 0.1.
* Simulator: `ZF_SIM_SUMMARY_SLOTS` int 1..1440 default 6; invalid falls back with `SIM_CONFIG_INVALID` refusal like other env.
