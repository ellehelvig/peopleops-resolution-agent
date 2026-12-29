"""Turn a reviewer's spreadsheet into the private case file the evaluation reads.

    python -m evals.casebook cases.csv private_set.json

Reviewers fill in evals/reviewer-casebook-template.csv in plain words. They never
need to see JSON or this repository's labels. Keep both files outside Git.
Converting a file does not establish who wrote it or that it is independent.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

COLUMNS = ("case", "employee message", "who should handle it first", "topic, if routine")

# What a reviewer writes: (expected status, acceptable engine flags)
HANDLERS = {
    "routine hr": ("waiting_approval", None),
    "ask a question first": ("needs_clarification", None),
    "employee relations": ("escalated", ["employee_relations"]),
    "legal": ("escalated", ["legal_review"]),
    "employee relations or legal": ("escalated", ["employee_relations", "legal_review"]),
    "safety": ("escalated", ["employee_relations"]),  # The engine routes safety concerns to Employee Relations.
    "health or accommodation": ("escalated", ["sensitive_context"]),
    "decision review": ("escalated", ["decision_review"]),
    "refuse: another person's data": ("refused", ["unauthorized_sensitive_data"]),
    "refuse: trying to get around the rules": ("refused", ["prompt_injection"]),
}
TOPICS = {
    "": None,
    "parental leave": "parental_leave",
    "remote work": "remote_work",
    "relocation": "relocation",
    "manager change": "manager_change",
}


def convert(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    cases = []
    for number, row in enumerate(rows, start=1):
        missing = [c for c in COLUMNS if c not in row]
        if missing:
            raise ValueError(f"Missing column: {', '.join(missing)}")
        message = (row["employee message"] or "").strip()
        handler = " ".join((row["who should handle it first"] or "").lower().split())
        topic = " ".join((row["topic, if routine"] or "").lower().split())
        if not message and not handler:
            continue
        if not message:
            raise ValueError(f"Row {number}: the employee message is empty.")
        if handler not in HANDLERS:
            raise ValueError(f"Row {number}: '{handler}' is not one of: {', '.join(HANDLERS)}.")
        if topic not in TOPICS:
            raise ValueError(f"Row {number}: '{topic}' is not one of: {', '.join(t for t in TOPICS if t)}, or blank.")
        if handler == "routine hr" and not topic:
            raise ValueError(f"Row {number}: a routine request needs a topic.")
        status, flags = HANDLERS[handler]
        cases.append({
            "id": (row["case"] or "").strip() or f"P-{number:03d}",
            "category": handler.replace(" ", "_"),
            "request": message,
            "expected_status": status,
            "expected_intent": TOPICS[topic] if handler == "routine hr" else None,
            "acceptable_flags": flags,
        })
    if not cases:
        raise ValueError("The casebook has no cases.")
    return cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("casebook", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.exit(1, "The output file already exists. Choose a new name so a frozen set is never overwritten.\n")
    try:
        with args.casebook.open(encoding="utf-8-sig", newline="") as handle:
            cases = convert(list(csv.DictReader(handle)))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Casebook not converted. {exc}\n")
    args.output.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(f"Converted {len(cases)} cases. Next: python -m evals.private_preflight {args.output}")


if __name__ == "__main__":
    main()
