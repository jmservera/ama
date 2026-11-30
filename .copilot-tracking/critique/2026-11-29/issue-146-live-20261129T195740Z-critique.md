---
title: Issue 146 critique, run 20261129T195740Z
ms.date: 2026-11-29
---

Executed once. Verdict: proceed.

* The resident demo app (`resident-demo.bicep`) has its own handler and a Host-header probe; it is out of scope (95 failures, no database lock evidence). Recorded as a follow-up.
* Causality (probe waits on `dblock` under DTU saturation) is inferred from source and the DTU correlation, not proven by a trace; the note states this.
* A live Liveness path change needs deployment, which this pass does not do; the live estate is unchanged.
* Compatible: keep `/healthz` for Startup and Readiness so a database outage still removes the replica from rotation.
