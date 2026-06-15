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


crm = load_module(
    "build_crm_note",
    Path("b2b-sales-agent") / "scripts" / "build_crm_note.py",
)


class CrmNoteTests(unittest.TestCase):
    def test_builds_required_crm_sections(self):
        note = crm.build_crm_note(
            lead_id="lead-123",
            pain_points=["Manual lead routing", "Slow demo follow-up"],
            current_stage="qualified_discovery",
            next_action="send_demo_slots",
            confidence_level="medium",
            qualification_level="sales_qualified",
            evidence=["Budget owner joined the conversation"],
        )

        self.assertEqual(note["lead_id"], "lead-123")
        self.assertEqual(note["pain_points"], ["Manual lead routing", "Slow demo follow-up"])
        self.assertEqual(note["current_stage"], "qualified_discovery")
        self.assertEqual(note["next_action"], "send_demo_slots")
        self.assertEqual(note["confidence_level"], "medium")
        self.assertEqual(note["qualification_level"], "sales_qualified")
        self.assertIn("Manual lead routing", note["summary"])
        self.assertIn("Next action: send_demo_slots", note["summary"])

    def test_rejects_booked_status_without_successful_booking(self):
        with self.assertRaises(ValueError) as context:
            crm.build_crm_note(
                lead_id="lead-123",
                pain_points=["Needs workflow automation"],
                current_stage="demo_requested",
                next_action="demo_booked",
                confidence_level="high",
                qualification_level="sales_qualified",
                demo_booking_succeeded=False,
            )

        self.assertIn("book_demo", str(context.exception))


if __name__ == "__main__":
    unittest.main()
