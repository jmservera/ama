# Critique: issue 1830 live (2026-12-01), executed once

Verdict: proceed. Change is read-only and narrow; reuses exit code 2 refusal path. Risk: argparse type error exits 2 with usage text rather than `REFUSED:`; acceptable since both are exit 2. Rejected alternative: clamping the value silently (hides bad input).
