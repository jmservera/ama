# Issue 2701 review (executed once)

Outcome: conformant with open items routed to later work.

* Admission goes through `rel.record`, so live approver, threshold and binding rules still apply; only the approver identity is a stand-in.
* Gate is the exact string `demo`; tests cover unset, `production`, `Demo`, `demo `.
* Forecast and read-only paths skip the write, so they rely on start-up provisioning.
* Open: deploy and live panel proof (owner image release); unrelated `test_device_registry_azure` failure; replicas with mismatched bindings are re-provisioned lazily and each supersedes the other's record only if bindings differ.
