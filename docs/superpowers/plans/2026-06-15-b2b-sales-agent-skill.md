# B2B Sales Agent Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a GitHub-ready Codex skill for B2B sales lead qualification and follow-up workflows.

**Architecture:** The installable skill lives in `b2b-sales-agent/`. Policy details are split into references. Python scripts provide deterministic CRM note and qualification checks with unit tests.

**Tech Stack:** Markdown, YAML, Python standard library `unittest`.

---

### Task 1: Skill Skeleton

**Files:**
- Create: `b2b-sales-agent/SKILL.md`
- Create: `b2b-sales-agent/agents/openai.yaml`

- [x] Write skill frontmatter with `name` and trigger-focused `description`.
- [x] Add workflow, tool discipline, reference routing, and helper script list.
- [x] Add UI metadata in `agents/openai.yaml`.

### Task 2: Policy References

**Files:**
- Create: `b2b-sales-agent/references/*.md`

- [x] Add tool contracts.
- [x] Add qualification rubric.
- [x] Add product-answering policy.
- [x] Add demo booking policy.
- [x] Add CRM note schema.
- [x] Add risk handoff policy.
- [x] Add conversation playbooks.

### Task 3: Helper Scripts With Tests

**Files:**
- Create: `tests/test_crm_note.py`
- Create: `tests/test_qualification_rules.py`
- Create: `b2b-sales-agent/scripts/build_crm_note.py`
- Create: `b2b-sales-agent/scripts/validate_lead_state.py`
- Create: `b2b-sales-agent/scripts/simulate_sales_dialogue.py`

- [x] Write failing tests for CRM note required sections and demo booking guardrail.
- [x] Write failing tests for qualification and high-risk handoff detection.
- [x] Implement scripts with Python standard library only.
- [x] Run tests and confirm pass.

### Task 4: GitHub Readiness

**Files:**
- Create: `README.md`
- Create: `LICENSE`
- Create: `.gitignore`
- Create: `examples/*.md`
- Create: `tests/fixtures/*.json`

- [x] Add install instructions.
- [x] Add test commands.
- [x] Add examples for vague inquiry, demo intake, and security handoff.
- [x] Run final validation.
