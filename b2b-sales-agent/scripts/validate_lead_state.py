#!/usr/bin/env python3
"""Deterministic lead qualification and handoff checks."""

from __future__ import annotations

import argparse
import json
import re


REQUIRED_FIELDS = [
    "company_size",
    "industry",
    "pain_points",
    "budget",
    "decision_maker",
    "timeline",
]

HIGH_RISK_KEYWORDS = {
    "contract": ["contract", "msa", "terms", "legal"],
    "security": ["security audit", "soc 2", "iso 27001", "penetration", "pentest", "dpa"],
    "custom_quote": ["custom quote", "discount", "pricing approval", "procurement"],
    "custom_commitment": ["custom implementation", "guarantee", "commit", "promise"],
}


def _has_value(value) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple, set)):
        return any(_has_value(item) for item in value)
    return True


def qualify_lead(state: dict) -> dict:
    """Score a lead state using the reference qualification rubric."""

    missing_fields = [field for field in REQUIRED_FIELDS if not _has_value(state.get(field))]
    known_count = len(REQUIRED_FIELDS) - len(missing_fields)
    pain_known = _has_value(state.get("pain_points"))
    budget_known = _has_value(state.get("budget"))
    decision_known = _has_value(state.get("decision_maker"))
    timeline_known = _has_value(state.get("timeline"))

    if not missing_fields and pain_known and budget_known and decision_known and timeline_known:
        qualification_level = "sales_qualified"
    elif known_count >= 3 and pain_known:
        qualification_level = "marketing_qualified"
    else:
        qualification_level = "needs_clarification"

    if qualification_level == "sales_qualified":
        confidence_level = "high"
    elif known_count >= 3:
        confidence_level = "medium"
    else:
        confidence_level = "low"

    return {
        "qualification_level": qualification_level,
        "confidence_level": confidence_level,
        "missing_fields": missing_fields,
        "known_fields": [field for field in REQUIRED_FIELDS if field not in missing_fields],
    }


def detect_handoff(message: str) -> dict:
    """Detect requests that require human escalation."""

    text = (message or "").lower()
    reasons = []

    for reason, keywords in HIGH_RISK_KEYWORDS.items():
        if any(re.search(rf"\b{re.escape(keyword)}\b", text) for keyword in keywords):
            reasons.append(reason)

    urgency = "high" if reasons else "low"
    return {
        "handoff_required": bool(reasons),
        "reason": ", ".join(reasons),
        "urgency": urgency,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and score a lead state JSON file.")
    parser.add_argument("input_json", help="Path to JSON lead state")
    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as handle:
        state = json.load(handle)

    print(json.dumps(qualify_lead(state), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
