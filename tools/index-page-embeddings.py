"""Index one embedding per extracted document page into the law store (issue 2829).

Idempotent: a page already embedded by the same model with the same text is skipped, so a rerun
after `python -m zava_forward.core.lawstore` seeding embeds only new or changed pages. The table
is created if missing (the same statement as infra/sql/page-embeddings.sql).

Usage (Azure SQL, one-off operator run with the Azure login):
    ZF_LAW_STORE=mssql ZF_SQL_SERVER=... ZF_SQL_DATABASE=... ZF_SQL_AUTH=default \
    ZF_LAW_BLOB_ACCOUNT_URL=... ZF_LAW_BLOB_CONTAINER=... AI_ENDPOINT=https://<account>.openai.azure.com \
    python tools/index-page-embeddings.py
Local test store: python tools/index-page-embeddings.py --sqlite DB_FILE BLOB_DIR
The embedding call uses the managed identity in Azure and `az account get-access-token` elsewhere.
AI_EMBEDDING_DEPLOYMENT overrides the deployment name (default text-embedding-3-small).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

from zava_forward.core import lawstore, page_embeddings


def azure_cli_token() -> str:
    return subprocess.run(
        [
            "az",
            "account",
            "get-access-token",
            "--resource",
            "https://cognitiveservices.azure.com",
            "--query",
            "accessToken",
            "-o",
            "tsv",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def main(argv: list[str]) -> int:
    if argv[:1] == ["--sqlite"] and len(argv) == 3:
        law = lawstore.LawStore(argv[1], argv[2])
    elif not argv:
        law = lawstore.LawStore.from_env()
        if law is None:
            sys.exit(
                "Set ZF_LAW_STORE=mssql (or ZF_LAW_DB and ZF_LAW_BLOBS) or pass --sqlite DB_FILE BLOB_DIR."
            )
    else:
        sys.exit(__doc__)
    embedder = page_embeddings.AzureEmbedder.from_env()
    if embedder is None:
        sys.exit("AI_ENDPOINT is not set; no embedding deployment to call.")
    if not os.environ.get("IDENTITY_ENDPOINT"):
        embedder.token = azure_cli_token
    print(json.dumps(page_embeddings.index_pages(law, embedder)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
