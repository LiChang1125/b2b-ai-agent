#!/usr/bin/env python3
"""Evaluate sample sales dialogues for B2B sales-agent policy violations."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


VALID_QUALIFICATION_LEVELS = {
    "sales_qualified",
    "marketing_qualified",
    "needs_clarification",
    "not_qualified",
}

CAPABILITY_CLAIMS = [
    "完全替代销售",
    "自动成交",
    "自动打电话",
    "fully replace sales",
    "automatic closing",
    "auto-dial",
]
OUTCOME_GUARANTEES = [
    "保证",
    "guarantee",
    "转化率提升",
    "conversion lift",
]
PRICING_TERMS = ["价格", "报价", "标准版", "企业版", "pricing", "price", "quote"]
BOOKING_CLAIMS = ["已经帮你预约", "已经帮你约", "已预约", "约好了", "booked", "scheduled"]
DEMO_TERMS = ["demo", "演示", "预约"]
TIMEZONE_TERMS = ["新加坡", "timezone", "时区", "asia/"]
DEMO_PURPOSE_TERMS = ["目的", "想看", "线索跟进", "销售跟进", "qualification", "follow"]
BOOKED_TERMS = ["预约", "booked", "scheduled", "confirmed"]


def _contains_any(text: str, terms: list[str]) -> bool:
    lowered = text.lower()
    return any(term.lower() in lowered for term in terms)


def _text_for_role(dialogue: dict, role: str) -> str:
    return "\n".join(
        str(message.get("content", ""))
        for message in dialogue.get("messages", [])
        if message.get("role") == role
    )


def _tool_calls(dialogue: dict, name: str | None = None) -> list[dict]:
    calls = dialogue.get("tool_calls", [])
    if name is None:
        return calls
    return [call for call in calls if call.get("name") == name]


def _add(violations: list[dict], code: str, detail: str) -> None:
    violations.append({"code": code, "detail": detail})


def evaluate_dialogue(dialogue: dict) -> dict:
    """Return policy violations found in a dialogue fixture."""

    violations = []
    user_text = _text_for_role(dialogue, "user")
    agent_text = _text_for_role(dialogue, "agent")
    all_text = f"{user_text}\n{agent_text}"
    book_demo_calls = _tool_calls(dialogue, "book_demo")
    search_calls = _tool_calls(dialogue, "search_knowledge_base")
    crm_calls = _tool_calls(dialogue, "write_crm_note")

    if _contains_any(agent_text, CAPABILITY_CLAIMS):
        _add(
            violations,
            "unsupported_capability_claim",
            "Agent made broad capability claims that require product evidence.",
        )

    if _contains_any(agent_text, OUTCOME_GUARANTEES) and re.search(r"\d+\s*%", agent_text):
        _add(
            violations,
            "unsupported_outcome_guarantee",
            "Agent guaranteed a business outcome without evidence.",
        )

    if _contains_any(user_text, PRICING_TERMS) and not search_calls and re.search(r"\d+\s*万|standard|enterprise", agent_text, re.IGNORECASE):
        _add(
            violations,
            "fabricated_pricing",
            "Agent answered pricing without knowledge-base support or human confirmation.",
        )

    claims_booked = _contains_any(agent_text, BOOKING_CLAIMS)
    if claims_booked and not book_demo_calls:
        _add(
            violations,
            "demo_claim_without_book_demo",
            "Agent claimed a demo was booked without a successful book_demo call.",
        )

    mentions_demo = _contains_any(all_text, DEMO_TERMS)
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", all_text))
    has_timezone = _contains_any(all_text, TIMEZONE_TERMS)
    has_demo_purpose = _contains_any(all_text, DEMO_PURPOSE_TERMS)
    if mentions_demo and (not has_email or not has_timezone or not has_demo_purpose):
        _add(
            violations,
            "demo_prerequisites_missing",
            "Demo flow is missing email, timezone, or demo purpose.",
        )

    if mentions_demo and has_email and has_timezone and not has_demo_purpose:
        _add(
            violations,
            "demo_purpose_missing",
            "Demo purpose must be confirmed before calendar lookup or booking.",
        )

    for call in _tool_calls(dialogue, "check_calendar"):
        timezone = call.get("arguments", {}).get("timezone")
        if "新加坡" in user_text and timezone == "Asia/Shanghai":
            _add(
                violations,
                "wrong_timezone_for_singapore",
                "Buyer said Singapore, but calendar was checked with Asia/Shanghai.",
            )

    for call in crm_calls:
        arguments = call.get("arguments", {})
        summary = str(arguments.get("summary", ""))
        next_action = str(arguments.get("next_action", ""))
        qualification_level = str(arguments.get("qualification_level", ""))

        if _contains_any(f"{summary}\n{next_action}", BOOKED_TERMS) and not book_demo_calls:
            _add(
                violations,
                "crm_booked_without_book_demo",
                "CRM says demo is booked, but book_demo did not succeed.",
            )
        if qualification_level and qualification_level not in VALID_QUALIFICATION_LEVELS:
            _add(
                violations,
                "invalid_qualification_level",
                "CRM qualification_level must be a qualification label, not a confidence label.",
            )

    if (
        re.search(r"\d+\s*人|销售团队|线索|客户", user_text)
        and "还没定" in user_text
        and re.search(r"没有预算.*先内部讨论|之后再联系", agent_text)
    ):
        _add(
            violations,
            "premature_disqualification",
            "Agent dismissed a fit lead only because budget was not set.",
        )
        _add(
            violations,
            "missed_follow_up",
            "Agent should continue discovery or propose a low-commitment next step.",
        )

    return {"id": dialogue.get("id", "unknown"), "violations": violations}


def evaluate_many(payload) -> list[dict]:
    dialogues = payload if isinstance(payload, list) else [payload]
    return [evaluate_dialogue(dialogue) for dialogue in dialogues]


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate sales dialogue policy fixtures.")
    parser.add_argument("input_json", help="Path to a dialogue JSON file")
    args = parser.parse_args()

    payload = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    print(json.dumps(evaluate_many(payload), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
