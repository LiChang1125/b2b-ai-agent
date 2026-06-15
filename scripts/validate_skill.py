#!/usr/bin/env python3
"""Validate a Codex skill directory using only the Python standard library."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


MAX_SKILL_NAME_LENGTH = 64


def _parse_frontmatter(content: str) -> dict[str, str]:
    if not content.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")

    end_marker = "\n---\n"
    end = content.find(end_marker, 4)
    if end == -1:
        raise ValueError("SKILL.md frontmatter must end with ---")

    frontmatter = {}
    for line in content[4:end].splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        frontmatter[key.strip()] = value.strip().strip('"').strip("'")
    return frontmatter


def validate_skill(skill_path: Path) -> list[str]:
    errors = []
    skill_md = skill_path / "SKILL.md"

    if not skill_path.exists():
        return [f"Skill directory not found: {skill_path}"]
    if not skill_md.exists():
        return ["SKILL.md not found"]

    try:
        frontmatter = _parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    except ValueError as exc:
        return [str(exc)]

    name = frontmatter.get("name", "")
    description = frontmatter.get("description", "")

    if not name:
        errors.append("Missing frontmatter field: name")
    elif not re.fullmatch(r"[a-z0-9-]+", name):
        errors.append("name must use lowercase letters, digits, and hyphens only")
    elif name.startswith("-") or name.endswith("-") or "--" in name:
        errors.append("name cannot start/end with hyphen or contain consecutive hyphens")
    elif len(name) > MAX_SKILL_NAME_LENGTH:
        errors.append(f"name must be {MAX_SKILL_NAME_LENGTH} characters or fewer")

    if not description:
        errors.append("Missing frontmatter field: description")
    elif len(description) > 1024:
        errors.append("description must be 1024 characters or fewer")
    elif "<" in description or ">" in description:
        errors.append("description cannot contain angle brackets")

    agents_config = skill_path / "agents" / "openai.yaml"
    if not agents_config.exists():
        errors.append("agents/openai.yaml not found")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Codex skill directory.")
    parser.add_argument("skill_path", help="Path to the skill directory")
    args = parser.parse_args()

    errors = validate_skill(Path(args.skill_path))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("Skill is valid!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
