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


simulator = load_module(
    "simulate_sales_dialogue",
    Path("b2b-sales-agent") / "scripts" / "simulate_sales_dialogue.py",
)


class SimulateSalesDialogueTests(unittest.TestCase):
    def test_simulates_multiple_conversations(self):
        conversations = [
            {
                "id": "conv-demo",
                "lead_state": {
                    "company_size": "250 employees",
                    "industry": "B2B SaaS",
                    "pain_points": ["Manual qualification"],
                    "budget": "Approved",
                    "decision_maker": "VP Sales",
                    "timeline": "This quarter",
                },
                "messages": [{"role": "buyer", "content": "Can we book a demo?"}],
            },
            {
                "id": "conv-risk",
                "lead_state": {"industry": "Fintech"},
                "messages": [
                    {
                        "role": "buyer",
                        "content": "Can you confirm custom contract terms and complete a security audit?",
                    }
                ],
            },
        ]

        results = simulator.simulate_many(conversations)

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["conversation_id"], "conv-demo")
        self.assertTrue(results[1]["handoff"]["handoff_required"])


if __name__ == "__main__":
    unittest.main()
