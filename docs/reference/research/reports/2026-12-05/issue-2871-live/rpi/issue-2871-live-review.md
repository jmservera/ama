# Review (single pass, post-implementation)

Execution: executed once. Outcome: conformant for the stated local scope; no open material findings.

* Sampler is root-only; children follow ParentBased, so traces stay whole. AI roots never take the routine ratio.
* Routine flag is a span attribute only; metrics attributes are unchanged.
* Simulator keeps all WARNING/ERROR logs; SDK INFO capped; summary flushes on exit.
* Routed later work: (1) AzureDiagnostics 12.15 GB/day diagnostic settings (infra, needs owner decision); (2) post-deploy re-measure of AppDependencies and console logs; (3) install OTLP exporter and azure-iot-hub in the dev environment so the baseline tests run.
