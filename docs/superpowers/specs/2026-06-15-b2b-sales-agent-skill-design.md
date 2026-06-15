# B2B Sales Agent Skill Design

## Goal

Create a GitHub-ready Codex skill for repeatable B2B sales agent workflows: lead qualification, safe product Q&A, demo scheduling, CRM notes, and human handoff.

## Architecture

The repository contains one installable skill directory, `b2b-sales-agent`, plus tests, examples, and project documentation. `SKILL.md` stays concise and procedural. Detailed policy lives in `references/`. Deterministic checks live in `scripts/` and are covered by unit tests.

## Workflow

The agent loads lead context, classifies the buyer message, collects missing qualification fields, answers product questions only through the knowledge base, schedules demos only after prerequisites, writes compliant CRM notes, and escalates high-risk requests.

## Guardrails

- Do not invent prices, features, cases, delivery promises, legal terms, or security claims.
- Escalate contract, legal, security audit, privacy, custom quote, and custom commitment requests.
- Confirm email, timezone, and demo purpose before booking.
- Clarify vague inquiries before pitching.
- CRM notes must include pain points, current stage, next action, and confidence level.
- Do not write booked demo status unless `book_demo` succeeded.

## Validation

Use `python -m unittest discover -s tests -v` for helper scripts and `quick_validate.py b2b-sales-agent` for skill metadata validation.
