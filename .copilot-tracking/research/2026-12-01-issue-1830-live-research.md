# Research: issue 1830 live (2026-12-01)

Disposition: executed. Planning Readiness: Ready.

* Prior state on main: preflight (`tools/rpi-preflight.py`), timing analyser (`tools/rpi-gate-timing.py`) and tests exist; r18 fixed a critical-chain hang. Criteria 1 (multi-receipt measurement), 3 (before/after benchmark) and 4 (independent review, hosted CI) stay unproven: no verified full receipt is retained on this host.
* New defect, reproduced on a synthetic receipt: `report --gap nan` and `--gap inf` silently report no waits and no idle gaps (every `gap > threshold` is false); `--gap -1` turns every adjacent command into a wait. All exit 0 with a plausible but wrong critical chain.
* Fix: validate `--gap` as finite and non-negative at argument parse time, refusing with the existing exit code 2.
* Tier: focused (read-only tool, no gate semantics or security control change).
