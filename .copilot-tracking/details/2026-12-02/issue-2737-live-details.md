# Issue 2737 phase details (2026-12-02)

* `src/core/.../chat_demo_meter.py`: constants `CHAT_CALLS_PER_REQUEST=6`, `CHAT_AGENT_DEPTH=2`; `_seed` takes `max_calls`, `max_depth` (default 2 and 1 for non-chat tasks); `ensure` passes the chat bounds; `ensure_assistant(store, capability, max_tokens)` for all `ai_registry`/assistants capabilities.
* `src/core/.../assistants.py`: `call()` seeds through `ensure_assistant` for every capability.
* `src/core/.../chat_routing.py`: `MAX_SUB_AGENTS=3`; `route_question` adds `agents` (list) and text naming all agents when two or more match; `agent` stays `general`.
* `src/core/.../chat_panel.py`: constants; fan-out in the model block with a per-agent span, CallContext (depth 2, shared root), typed parse, repair if budget remains; merged sections with agent headings.
* `src/api/.../web/chat.js`: depth copy.
* Tests: `test_chat_routing.py`, `test_chat_panel.py`, `test_chat_demo_meter.py`, `test_chat_widget_focus.py` (existing limits expectations updated).
