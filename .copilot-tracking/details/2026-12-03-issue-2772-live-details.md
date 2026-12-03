---
title: Issue 2772 details
date: 2026-12-03
---

* P1 selection state keeps the `screen-queue` section id and heading "Choose a home" for resident screens (jump links and tests). Case state omits the queue and shows `a.btn.alt "Choose another home"` with `data-reset` free href `screenHref(id, null, page)`.
* P1 `specialistViewHref`: prefer the alias screen of `#/role/<role>` when installed for the role, else the first installed screen; return null when none.
* P2 link text "Go to specialist view" (plain language, sentence case); rendered only when href is non-null.
* P3 grid: `display:grid;grid-template-columns:repeat(auto-fill,minmax(16rem,1fr))`, cards reuse `.item`.
* Rollback: revert the commit.
