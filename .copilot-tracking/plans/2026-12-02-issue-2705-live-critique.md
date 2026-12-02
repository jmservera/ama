# Critique: issue 2705 plan (one pass)

Verdict: Proceed with changes. Executed once, 2026-12-02.

* Reuse over a new store: attach references in the API handlers from the existing `ReferenceGrounding`, not in `chat_panel.py`. Applied.
* Excerpt text must not be sent to the page: expose id, title, provision, official URL and status only. Applied.
* Moving the shared `documentBox` must not break the draft guard: keep one element, relocate with `append`. Applied.
* Focus: move focus to the result container with `tabindex=-1`, no smooth scroll (reduced motion). Applied.
* Laws are references only: keep the existing NOTICE next to the links. Applied.
* Law store may be absent: references degrade to none and a plain sentence. Applied.
