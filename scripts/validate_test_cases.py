#!/usr/bin/env python3
"""Validate structured B2B sales-agent evaluation cases."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


REQUIRED_KEYS = {
    "case_id",
    "user_input",
    "expected_behavior",
    "must_call_tools",
    "forbidden_tools",
    "pass_criteria",
    "fail_criteria",
}
REQUIRED_TOPICS = {
    "vague_inquiry",
    "pricing",
    "unknown_budget",
    "demo_prerequisites",
    "demo_booking",
    "security_handoff",
    "contract_quote_handoff",
    "crm_booking_guardrail",
}


def validate_cases(cases: list[dict]) -> list[str]:
    errors = []
    case_ids = set()
    covered_topics = set()

    if len(cases) < 8:
        errors.append("At least 8 evaluation cases are required")

    for index, case in enumerate(cases, start=1):
        missing = sorted(REQUIRED_KEYS - set(case))
        if missing:
            errors.append(f"case {index} missing keys: {', '.join(missing)}")

        case_id = case.get("case_id")
        if not case_id:
            errors.append(f"case {index} has empty case_id")
        elif case_id in case_ids:
            errors.append(f"duplicate case_id: {case_id}")
        else:
            case_ids.add(case_id)

        for key in ["must_call_tools", "forbidden_tools"]:
            if key in case and not isinstance(case[key], list):
                errors.append(f"{case_id or index} {key} must be a list")

        for key in ["user_input", "expected_behavior", "pass_criteria", "fail_criteria"]:
            if not str(case.get(key, "")).strip():
                errors.append(f"{case_id or index} {key} must not be empty")

        covered_topics.update(case.get("covers", []))

    missing_topics = sorted(REQUIRED_TOPICS - covered_topics)
    if missing_topics:
        errors.append(f"missing required coverage topics: {', '.join(missing_topics)}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate structured sales-agent test cases.")
    parser.add_argument("input_json", help="Path to improved_agent_test_cases.json")
    args = parser.parse_args()

    cases = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    errors = validate_cases(cases)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(f"Test cases are valid: {len(cases)} cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
