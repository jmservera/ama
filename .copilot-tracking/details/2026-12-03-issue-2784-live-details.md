---
title: Issue 2784 phase details
ms.date: 2026-12-03
---

## Areas and sources

| Area | Source | Required value (assumed where 2781 is absent) |
| --- | --- | --- |
| deployment | `tools/demo_preflight.py` az checks | revisions healthy, health 200, API build commit known |
| Aadi | `/api/me` | Retrofit Programme Manager Aadi Kapoor; mine count 133 |
| ZF-2025-0031 | `/api/cases/ZF-2025-0031` | EPC and Survey present; Design and Consent absent; owner Aadi Kapoor; handoff to Miguel Garcia overdue and unconfirmed; 0 AI suggestions |
| ZF-2025-0029 | case plus `/sensors` | sensor sharing withheld; AI summary permission BLOCKED without resident sign-in |
| sensors | `/api/map?sensors=1`, `/sensors` | cohort of 20 homes, 10 granted and 10 declined; ZF-2025-0030 fresh; ZF-2025-0355 has readings |
| AI | `/api/law/sources`, `/api/assistants` | 16 sources, 1313 provisions; release in force; expiry upper bound after 2026-12-14 11:30 CET else warn; `--with-model-call` optional |
| wow figure | `/api/handoffs/unaccepted` | N overdue unconfirmed handoffs, X owned by Aadi, includes ZF-2025-0031 |
| time values | case and handoff | handoff still overdue relative to the demo date; days in stage numeric |
