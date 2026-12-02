---
title: Issue 2738 review
ms.date: 2026-12-02
---

# Review (executed once, after implementation)

Boundary: the committed diff for #2738. Outcome: no significant findings; follow-ups routed to later work.

Web guidelines (fetched 2026-12-02 from the vercel-labs source), applied to `chat.js` and `style.css` changes:

* `chat.js:315-322` toggle removal: no orphaned label or control; the lookup panel's checkbox keeps label and single hit target. Pass.
* `chat.js` alerts panel: the new notice is a static `<p>`, not an async update, so no `aria-live` needed; the one `role=status` node is unchanged. Pass.
* `style.css` `.regulatory-ai-notice`: margin only, no `transition`, no outline changes. Pass.
* Copy: active voice, sentence case consistent with the surrounding panel; the "In plain words" prefix removal leaves complete sentences. Pass.

Findings:

* R1 (low, follow-up): the alert card says "No AI model is used for any role" next to "This explanation is AI generated". Owner to reword one of them.
* R2 (low, follow-up): live after-state needs a deployed image; axe was not run on the changed panel.
* R3 (info): witness recorded "source already dirty" at implement-start because of the reverted draft and evidence files; disclosed in the changes record.
