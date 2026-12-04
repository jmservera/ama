# Review: issue 2684 (2026-12-01)

Execution: one review of the final diff. Outcome: conformant for the delivered scope; open work routed to follow-ups.

* Guard: only the thread's own case id tokens are exempt; a different id is still withheld (tested). Short-circuit order of the withhold checks is unchanged.
* Reason codes: fixed vocabulary, token classes only, no values (tested with a figure canary).
* Live change: limited to removing the stray container and setting the intended image; healthz verified.
* Not delivered, routed to follow-up: deploy an image with the fix and observe a live `withhold_reason`; deploy-time check for unexpected or crash-looping containers; why the rules fallback did not answer this question.
* Human review and hosted CI remain required; nothing was pushed.
