# Issue 2701 plan critique (executed once)

Verdict: Proceed with changes.

* C1 Provisioning only at start-up misses expiry and binding drift: add a lazy ensure on a denied admission outside read-only contexts. Applied.
* C2 A placeholder that fails `valid_named_human_approver` would break live admission: use a name that passes validators and label it a demo stand-in. Applied.
* C3 Production must not change: gate on exact `ZF_DEPLOYMENT_PROFILE=demo`; add tests for production and unset profile. Applied.
* C4 Do not supersede a valid in-force release: ensure checks assessment first. Applied.
* C5 Cannot prove live Azure for an undeployed branch: record as unproven. Accepted.
