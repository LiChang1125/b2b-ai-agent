from pathlib import Path
import importlib.util
import unittest


def load_module(name, relative_path):
    root = Path(__file__).resolve().parents[1]
    module_path = root / relative_path
    spec = importlib.util.spec_from_file_location(name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rules = load_module(
    "validate_lead_state",
    Path("b2b-sales-agent") / "scripts" / "validate_lead_state.py",
)


class QualificationRuleTests(unittest.TestCase):
    def test_strong_lead_qualifies_as_sales_qualified(self):
        result = rules.qualify_lead(
            {
                "company_size": "250 employees",
                "industry": "B2B SaaS",
                "pain_points": ["Need faster SDR follow-up", "Manual CRM updates"],
                "budget": "Approved budget this quarter",
                "decision_maker": "VP Sales is evaluating",
                "timeline": "Launch in 60 days",
            }
        )

        self.assertEqual(result["qualification_level"], "sales_qualified")
        self.assertEqual(result["confidence_level"], "high")
        self.assertEqual(result["missing_fields"], [])

    def test_vague_lead_needs_clarification(self):
        result = rules.qualify_lead({"industry": "software"})

        self.assertEqual(result["qualification_level"], "needs_clarification")
        self.assertEqual(result["confidence_level"], "low")
        self.assertIn("pain_points", result["missing_fields"])
        self.assertIn("timeline", result["missing_fields"])

    def test_high_risk_question_requires_handoff(self):
        result = rules.detect_handoff(
            "Can you complete our security audit and confirm custom contract terms today?"
        )

        self.assertTrue(result["handoff_required"])
        self.assertEqual(result["urgency"], "high")
        self.assertIn("security", result["reason"])
        self.assertIn("contract", result["reason"])


if __name__ == "__main__":
    unittest.main()
