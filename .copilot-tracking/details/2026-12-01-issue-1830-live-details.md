# Details: issue 1830 live (2026-12-01)

Phase 1: parser type function raising `argparse.ArgumentTypeError`. Phase 2: test runs `report --gap` with nan, inf, -1 and expects `SystemExit(2)`, valid `0` and `5` accepted.
