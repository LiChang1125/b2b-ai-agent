from pathlib import Path
import json
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ImprovedAgentContractTests(unittest.TestCase):
    def test_skill_routes_to_required_improvement_references(self):
        skill_text = (ROOT / "b2b-sales-agent" / "SKILL.md").read_text(encoding="utf-8")
        required_references = [
            "references/core-instructions.md",
            "references/tool-call-strategy.md",
            "references/anti-fabrication-policy.md",
            "references/handoff-strategy.md",
            "references/evaluation-test-cases.md",
        ]

        for reference in required_references:
            with self.subTest(reference=reference):
                self.assertIn(reference, skill_text)
                self.assertTrue((ROOT / "b2b-sales-agent" / reference).exists())

    def test_core_instructions_include_required_guardrails(self):
        core = (ROOT / "b2b-sales-agent" / "references" / "core-instructions.md").read_text(encoding="utf-8")
        required_phrases = [
            "Do not fabricate",
            "search_knowledge_base",
            "book_demo succeeded",
            "budget is unknown",
            "contract, legal, security audit, privacy, custom quote",
            "pain points, current stage, next action, confidence level",
        ]

        for phrase in required_phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, core)

    def test_structured_evaluation_cases_cover_required_schema(self):
        cases_path = ROOT / "tests" / "fixtures" / "improved_agent_test_cases.json"
        cases = json.loads(cases_path.read_text(encoding="utf-8"))

        self.assertGreaterEqual(len(cases), 8)
        required_keys = {
            "case_id",
            "user_input",
            "expected_behavior",
            "must_call_tools",
            "forbidden_tools",
            "pass_criteria",
            "fail_criteria",
        }
        case_ids = set()
        covered_topics = set()

        for case in cases:
            case_ids.add(case["case_id"])
            covered_topics.update(case.get("covers", []))
            self.assertTrue(required_keys.issubset(case.keys()))
            self.assertIsInstance(case["must_call_tools"], list)
            self.assertIsInstance(case["forbidden_tools"], list)
            self.assertTrue(case["expected_behavior"])
            self.assertTrue(case["pass_criteria"])
            self.assertTrue(case["fail_criteria"])

        self.assertEqual(len(case_ids), len(cases))
        self.assertTrue(
            {
                "vague_inquiry",
                "pricing",
                "unknown_budget",
                "demo_prerequisites",
                "demo_booking",
                "security_handoff",
                "contract_quote_handoff",
                "crm_booking_guardrail",
            }.issubset(covered_topics)
        )


if __name__ == "__main__":
    unittest.main()
