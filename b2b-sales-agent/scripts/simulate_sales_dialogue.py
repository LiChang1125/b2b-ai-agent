#!/usr/bin/env python3
"""Smoke-check sample sales conversations against handoff and qualification rules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import importlib.util


def _load_validate_module():
    module_path = Path(__file__).with_name("validate_lead_state.py")
    spec = importlib.util.spec_from_file_location("validate_lead_state", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def simulate(conversation: dict) -> dict:
    rules = _load_validate_module()
    messages = conversation.get("messages", [])
    latest_text = "\n".join(str(message.get("content", "")) for message in messages)
    lead_state = conversation.get("lead_state", {})
    return {
        "conversation_id": conversation.get("id", "unknown"),
        "qualification": rules.qualify_lead(lead_state),
        "handoff": rules.detect_handoff(latest_text),
    }


def simulate_many(payload) -> list[dict]:
    """Simulate one conversation object or a list of conversation objects."""

    conversations = payload if isinstance(payload, list) else [payload]
    return [simulate(conversation) for conversation in conversations]


def main() -> int:
    parser = argparse.ArgumentParser(description="Simulate sample sales dialogue checks.")
    parser.add_argument("input_json", help="Path to a conversation JSON file")
    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as handle:
        payload = json.load(handle)

    print(json.dumps(simulate_many(payload), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
