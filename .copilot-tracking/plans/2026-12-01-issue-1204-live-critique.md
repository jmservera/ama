# Critique: issue 1204 live (2026-12-01), executed once

Verdict: proceed. Change is one expression in the checker plus one regression test. Risk: weakening detection. Mitigation: streak still counts ticks with pending work and no action regardless of capacity, so the existing recovery test is unchanged. Alternative of counting only below-cap ticks rejected: it would alter documented behavior. Tools-only, focused tier; no src change, so no FULL gate.
