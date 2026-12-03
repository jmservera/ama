# Demo baseline reset (issue 2783). Dry run by default; APPLY=1 writes.
# Needs ZF_DEPLOYMENT_PROFILE=demo, ZF_AZURE_RESOURCE_GROUP=ama and a session cookie
# from `python3 scripts/demo/demo_session.py`.
.PHONY: demo-reset
demo-reset:
	python3 scripts/demo/reset_demo_baseline.py --target demo $(if $(APPLY),--apply,) $(ARGS)

# Read-only baseline check (issue 2784).
.PHONY: demo-check
demo-check:
	python3 scripts/demo/check_demo_baseline.py $(ARGS)
