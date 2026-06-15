#!/usr/bin/env python3
"""Build guarded CRM note payloads for the B2B sales agent skill."""

from __future__ import annotations

import argparse
import json
from typing import Iterable


BOOKED_ACTIONS = {"demo_booked", "demo_scheduled", "confirmed_demo"}
QUALIFICATION_LEVELS = {
    "sales_qualified",
    "marketing_qualified",
    "needs_clarification",
    "not_qualified",
}
CONFIDENCE_LEVELS = {"high", "medium", "low"}


def _require_text(name: str, value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} is required")
    return value.strip()


def _normalize_list(values: Iterable[str] | None) -> list[str]:
    if values is None:
        return []
    normalized = [str(value).strip() for value in values if str(value).strip()]
    return normalized


def build_crm_note(
    *,
    lead_id: str,
    pain_points: Iterable[str],
    current_stage: str,
    next_action: str,
    confidence_level: str,
    qualification_level: str,
    evidence: Iterable[str] | None = None,
    demo_booking_succeeded: bool = False,
) -> dict:
    """Return a CRM payload and summary that meet the skill guardrails."""

    lead_id = _require_text("lead_id", lead_id)
    current_stage = _require_text("current_stage", current_stage)
    next_action = _require_text("next_action", next_action)
    confidence_level = _require_text("confidence_level", confidence_level)
    qualification_level = _require_text("qualification_level", qualification_level)

    if confidence_level not in CONFIDENCE_LEVELS:
        raise ValueError(f"confidence_level must be one of {sorted(CONFIDENCE_LEVELS)}")
    if qualification_level not in QUALIFICATION_LEVELS:
        raise ValueError(f"qualification_level must be one of {sorted(QUALIFICATION_LEVELS)}")
    if next_action in BOOKED_ACTIONS and not demo_booking_succeeded:
        raise ValueError("Do not write booked demo status unless book_demo succeeded")

    pain_point_list = _normalize_list(pain_points)
    if not pain_point_list:
        raise ValueError("pain_points must include at least one concrete pain or 'unknown'")
    evidence_list = _normalize_list(evidence)

    summary_lines = [
        f"Pain points: {', '.join(pain_point_list)}",
        f"Current stage: {current_stage}",
        f"Next action: {next_action}",
        f"Confidence level: {confidence_level}",
    ]
    if evidence_list:
        summary_lines.append(f"Evidence: {', '.join(evidence_list)}")

    return {
        "lead_id": lead_id,
        "pain_points": pain_point_list,
        "current_stage": current_stage,
        "next_action": next_action,
        "confidence_level": confidence_level,
        "qualification_level": qualification_level,
        "evidence": evidence_list,
        "summary": "\n".join(summary_lines),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a guarded CRM note JSON payload.")
    parser.add_argument("input_json", help="Path to JSON input")
    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    note = build_crm_note(**payload)
    print(json.dumps(note, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
