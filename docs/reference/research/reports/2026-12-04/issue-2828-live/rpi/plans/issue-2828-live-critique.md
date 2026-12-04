# Critique: issue 2828 live plan (single pass, 2026-12-04)

Verdict: proceed with changes applied directly.

* Risk: replacing a passing draft lowers the generative-origin rate. Accepted: a wrong-by-omission answer is worse than an honest rules answer; the prompt hint targets the omission first.
* Risk: false pass if a case fact in the reply contains "24 hours". Accepted for demo; the check runs on the reply text only for law questions.
* Risk: reference read adds one cheap local read on law answers only. Accepted.
* Gap check wording cannot be proven live without deployment: record as unproven, do not claim success.
* Order violation caught: source edit was drafted before the plan witness; it was parked as a patch and reapplied after plan-done.
