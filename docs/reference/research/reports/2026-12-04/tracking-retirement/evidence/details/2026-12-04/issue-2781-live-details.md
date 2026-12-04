# Details, issue 2781 live

Phase 2: in check_flagship, stray = documents with ai_derivative set and no demo_document_seed marker; row "gap check reads only the seeded EPC and Survey files" is required and lists ids. Test: test_unseeded_readable_file_fails_gap_check_row. Patch parked at /tmp/2781-fix.patch until implement-start.
Phase 3: python3 -m ruff format --isolated --line-length 100 --check and ruff check; python3 -m unittest discover -s scripts/demo; python3 scripts/demo/check_demo_baseline.py --skip-deployment.
