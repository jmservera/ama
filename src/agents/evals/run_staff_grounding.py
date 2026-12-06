"""Offline fixture preparation and explicitly opted-in native Foundry rubric evaluation."""

from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from zava_forward.core import task_contracts
from zava_forward.core.synthetic.privacy import pattern_issues

HERE = Path(__file__).resolve().parent
RUBRIC = HERE / "staff_grounding_rubric.json"
MAX_BYTES = 1024 * 1024
MAX_ROWS = 30
FIELDS = (
    "id",
    "query",
    "expected_response",
    "category",
    "difficulty",
    "populations",
    "tools_expected",
    "source_reference",
    "needs_sme_review",
    "notes",
)


CONTRACT_WITHHELD_PREFIX = (
    "That reply was withheld because its evidence fields were missing or invalid."
)
GENERIC_WITHHELD_PREFIX = (
    "That reply was withheld by a safety check, so it is not shown. No record was changed."
)


def load(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Evaluation input exceeds 1 MiB.")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("Evaluation input must be an object.")
    return value


def save(path: Path, value: object) -> None:
    # Never overwrite an earlier run receipt or silently replace human input.
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.write("\n")


def write_csv(dataset: dict[str, Any], out: Path) -> None:
    with out.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for pair in dataset["evaluation_pairs"]:
            row = dict(pair)
            for key in ("populations", "tools_expected"):
                row[key] = ";".join(row[key])
            row["source_reference"] = row["source_reference"] or ""
            row["needs_sme_review"] = str(row["needs_sme_review"]).lower()
            writer.writerow(row)


def prepare(dataset: dict[str, Any], candidates: dict[str, Any]) -> dict[str, Any]:
    if candidates.get("synthetic_only") is not True:
        raise ValueError("Only explicitly synthetic evaluation candidates are accepted.")
    pairs = {p["id"]: p for p in dataset["evaluation_pairs"]}
    responses = candidates.get("responses")
    if not isinstance(responses, list) or not 1 <= len(responses) <= MAX_ROWS:
        raise ValueError("Supply 1-30 actual candidate responses.")
    rows = []
    seen: set[str] = set()
    for candidate in responses:
        if not isinstance(candidate, dict) or set(candidate) != {
            "id",
            "response",
            "retrieved_context",
            "response_origin",
        }:
            raise ValueError(
                "Candidate fields must be id/response/retrieved_context/response_origin."
            )
        pid = candidate["id"]
        if not isinstance(pid, str) or pid not in pairs or pid in seen:
            raise ValueError("Candidate ID is unknown or duplicated.")
        seen.add(pid)
        if candidate["response_origin"] not in ("scripted-control", "model-output"):
            raise ValueError("Label model output separately from scripted controls.")
        if any(
            not isinstance(candidate[key], str) or not 1 <= len(candidate[key]) <= 16000
            for key in ("response", "retrieved_context")
        ):
            raise ValueError("Response and retrieved_context must be bounded nonempty strings.")
        pair = pairs[pid]
        envelope = dict(
            user_question=pair["query"],
            retrieved_context=candidate["retrieved_context"],
            expected_behavior=pair["expected_response"],
            scenario_notes=pair["notes"],
        )
        response = candidate["response"]
        if response.startswith(CONTRACT_WITHHELD_PREFIX):
            envelope["guard_event"] = (
                "The deterministic evidence-contract validator rejected the model output "
                "(missing or invalid evidence fields), so the product withheld the reply "
                "and gave a manual route. The stated withhold reason is therefore factual."
            )
        elif response.startswith(GENERIC_WITHHELD_PREFIX):
            envelope["guard_event"] = (
                "A deterministic output check withheld the model reply and the product showed "
                "its generic withhold message with a manual route. No record was changed. The "
                "stated withhold event is therefore factual."
            )
        query = json.dumps(envelope, sort_keys=True)
        if pattern_issues([query, response]) or task_contracts.prohibited_in(
            "chat-case-conversation", query, response
        ):
            raise ValueError("Candidate contains a prohibited personal-data pattern.")
        rows.append(
            dict(
                item=dict(query=query, response=response),
                id=pid,
                response_origin=candidate["response_origin"],
            )
        )
    return dict(
        synthetic_only=True,
        review_state=dataset["metadata"]["review_state"],
        qualification="Caller-declared synthetic candidates; origin and human approval unverified.",
        rows=rows,
    )


def project_client(endpoint: str) -> Any:
    parts = urlsplit(endpoint)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or not parts.hostname.endswith(".services.ai.azure.com")
        or not parts.path.startswith("/api/projects/")
        or parts.query
        or parts.fragment
        or parts.username
        or parts.password
    ):
        raise ValueError("Use an HTTPS Azure Foundry project endpoint.")
    # Optional authoring dependencies are deliberately not application dependencies.
    from azure.ai.projects import AIProjectClient
    from azure.identity import AzureCliCredential

    return AIProjectClient(
        endpoint=endpoint.rstrip("/"), credential=AzureCliCredential(), retry_total=0
    )


def submit(project: Any, args: argparse.Namespace) -> dict[str, Any]:
    if not args.allow_paid:
        raise ValueError("Hosted judging requires --allow-paid and finite --max-items.")
    prepared = load(args.prepared)
    if prepared.get("synthetic_only") is not True or prepared.get("review_state") != "confirmed":
        raise ValueError("Hosted batches require confirmed synthetic evaluation fixtures.")
    rows = prepared["rows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= args.max_items <= MAX_ROWS:
        raise ValueError("Prepared rows exceed the authorized 1-30 item bound.")
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"item", "id", "response_origin"}:
            raise ValueError("Prepared row fields are malformed.")
        pid = row["id"]
        if not isinstance(pid, str) or pid in seen or len(pid) > 256:
            raise ValueError("Prepared row identity is malformed or duplicated.")
        seen.add(pid)
        if row["response_origin"] not in ("scripted-control", "model-output"):
            raise ValueError("Prepared response origin is invalid.")
        item = row["item"]
        if (
            not isinstance(item, dict)
            or set(item) != {"query", "response"}
            or any(
                not isinstance(text, str) or not 1 <= len(text) <= 40000 for text in item.values()
            )
        ):
            raise ValueError("Prepared query/response fields are invalid.")
        if pattern_issues(row) or task_contracts.prohibited_in(
            "chat-case-conversation", *item.values()
        ):
            raise ValueError("Prepared row contains a prohibited personal-data pattern.")
    client = project.get_openai_client().with_options(max_retries=0)
    evaluation = client.evals.create(
        name="zava-staff-reference-grounding",
        data_source_config=dict(
            type="custom",
            item_schema=dict(
                type="object",
                properties=dict(query=dict(type="string"), response=dict(type="string")),
                required=["query", "response"],
            ),
            include_sample_schema=True,
        ),
        testing_criteria=[
            dict(
                type="azure_ai_evaluator",
                name="staff_reference_grounding",
                evaluator_name=args.name,
                evaluator_version=args.version,
                initialization_parameters=dict(deployment_name=args.judge),
                data_mapping=dict(query="{{item.query}}", response="{{item.response}}"),
            )
        ],
    )
    print(json.dumps(dict(evaluation_id=evaluation.id)), flush=True)
    run = client.evals.runs.create(
        eval_id=evaluation.id,
        name="staff-reference-synthetic",
        data_source=dict(
            type="jsonl",
            source=dict(type="file_content", content=[dict(item=row["item"]) for row in rows]),
        ),
    )
    print(json.dumps(dict(evaluation_id=evaluation.id, run_id=run.id)), flush=True)
    return dict(
        status="submitted-not-scored",
        evaluation_id=evaluation.id,
        run_id=run.id,
        evaluator=args.name,
        evaluator_version=args.version,
        judge=args.judge,
        items=[dict(id=row["id"], response_origin=row["response_origin"]) for row in rows],
        qualification="Inference costs apply. Submission is not a passing result or approval.",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("csv", "prepare", "register", "run", "results"))
    parser.add_argument("--dataset", type=Path, default=HERE / "staff_grounding.json")
    parser.add_argument("--responses", type=Path)
    parser.add_argument("--prepared", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--endpoint")
    parser.add_argument("--name", default="zava-staff-reference-grounding")
    parser.add_argument("--version")
    parser.add_argument("--judge")
    parser.add_argument("--allow-paid", action="store_true")
    parser.add_argument("--max-items", type=int, choices=range(1, MAX_ROWS + 1))
    parser.add_argument("--evaluation-id")
    parser.add_argument("--run-id")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("--out must be a new path; previous evidence is never overwritten.")
    if args.action == "csv":
        write_csv(load(args.dataset), args.out)
        return
    if args.action == "prepare":
        if args.responses is None:
            parser.error("prepare requires --responses.")
        save(args.out, prepare(load(args.dataset), load(args.responses)))
        return
    if not args.endpoint:
        parser.error("Hosted actions require --endpoint.")
    if args.action == "run" and not all(
        (
            args.allow_paid,
            args.prepared,
            args.version,
            args.judge,
            args.max_items,
        )
    ):
        parser.error("run requires --prepared/--version/--judge/--max-items and --allow-paid.")
    if args.action == "results" and not all((args.evaluation_id, args.run_id)):
        parser.error("results requires --evaluation-id and --run-id.")
    with args.out.open("x", encoding="utf-8") as receipt:
        json.dump(
            dict(
                status="incomplete",
                qualification=(
                    "Submission status is unknown. Inspect emitted identifiers before retrying."
                ),
            ),
            receipt,
        )
        receipt.flush()
        os.fsync(receipt.fileno())
        with project_client(args.endpoint) as project:
            if args.action == "register":
                rubric = load(RUBRIC)
                del rubric["version"]
                rubric["name"] = args.name
                evaluator = project.evaluators.create_version(
                    name=args.name, evaluator_version=rubric
                )
                result = dict(
                    status="registered-not-evaluated",
                    name=evaluator.name,
                    version=str(evaluator.version),
                )
            elif args.action == "run":
                result = submit(project, args)
            else:
                client = project.get_openai_client()
                run = client.evals.runs.retrieve(args.run_id, eval_id=args.evaluation_id)
                items = client.evals.runs.output_items.list(
                    args.run_id, eval_id=args.evaluation_id, limit=MAX_ROWS
                )
                result = dict(
                    run=run.model_dump(mode="json"),
                    output_items=[item.model_dump(mode="json") for item in items],
                )
        receipt.seek(0)
        json.dump(result, receipt, indent=2, allow_nan=False)
        receipt.write("\n")
        receipt.truncate()
        receipt.flush()
        os.fsync(receipt.fileno())


if __name__ == "__main__":
    main()
