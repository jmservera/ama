# Critique: issue 2771 plan (2026-12-03), executed once

Verdict: proceed with amendments, all applied directly.

* Do not edit `ai_prompts.PROMPTS["message"]`: the held-out freeze pins its hash. Applied: steering text stays in the facts block.
* Representative cases must keep the staff-only fallback. Applied: needs-based fallback only when no representative.
* The compose link can exceed browser URL limits. Applied: 7500-character guard with a message.
* Resident email and phone must stay out of the model prompt. Applied: contact is used only in browser for `to`; a test asserts it.
* Live proof requires a deploy this task may not do. Applied: live criteria are recorded unproven, not claimed.
