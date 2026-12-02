# One-off seed image: the deployed API image plus the dated regulatory snapshots (Refs #2697).
# Build from a context holding only `regulatory/`, for example:
#   tmp=$(mktemp -d) && cp -r docs/reference/regulatory "$tmp/" &&
#   docker build -f infra/law-seed.Dockerfile --build-arg BASE=<acr>/zava-forward-api:<tag> -t <acr>/zava-forward-api:<seed-tag> "$tmp"
# Then run `python infra/scripts/seed_law_store.py` in a private-network job on this image.
ARG BASE
FROM ${BASE}
COPY regulatory /seed/regulatory
