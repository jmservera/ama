---
title: Issue 2710 live review
description: Single post-implementation review of the employee chat UX change
ms.date: 2026-12-02
---

## Execution and outcome

Review executed once on the exact diff and the local evidence. Outcome: conformant for the demo scope, with the
follow-ups below. No material finding is open.

## Findings

* Low: the Escape handler uses `openPanel.querySelector("summary")`; real DOM supports it and the Node stub tests never
  open a panel, so it is safe today. Prefer a stored summary reference if the stub grows.
* Low: the closed header can wrap Chat size and Close onto a second row at narrow widths (seen at 512 px). It stays
  usable; desktop is the owner scope.
* Info: Source labels drop the record id; the id remains in the full-text disclosure for audit.
* Gap: the live Azure demo apps were not redeployed, so the live view is unproven. web-design-guidelines source
  fetch was not performed. The full api suite did not finish; 674 chat-related tests and the required accessibility
  and content tests passed.

## Routing

Later work: live deployment check once the coordinator or owner deploys; optional header polish for narrow widths.
