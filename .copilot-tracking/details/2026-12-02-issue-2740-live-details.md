---
title: Issue 2740 live phase details
description: File level details for the plan
ms.date: 2026-12-02
---

* P1 `src/api/src/zava_forward/api/web/chat.js` `regulatorySources`: append `GroundingReader.button("reference/" + source.id)` after the source line when it returns a node.
* P2 `src/api/src/zava_forward/api/server.py` document route: remove the allowlist branch. `src/core/.../reference_grounding.py`: delete `DISPLAYABLE_SOURCES`. `src/api/checks/grounding_reader_browser_check.py`: pick the first source.
* P3 `grounding-reader.js` `ID = /^[a-z0-9-]+@v\d+#\d{4,}$/`.
* P4 `src/api/tests/test_lawstore.py` (route), `src/api/tests/test_grounding_reader.py` (pattern, wiring, every TOPICS capability).
