from pathlib import Path
import importlib.util
import json
import unittest


def load_module(name, relative_path):
    root = Path(__file__).resolve().parents[1]
    module_path = root / relative_path
    spec = importlib.util.spec_from_file_location(name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


policy = load_module(
    "evaluate_dialogue_policy",
    Path("scripts") / "evaluate_dialogue_policy.py",
)


class DialoguePolicyCaseTests(unittest.TestCase):
    def test_problem_dialogues_flag_expected_violations(self):
        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "tests" / "fixtures" / "problem_dialogues.json").read_text(encoding="utf-8"))

        for case in cases:
            with self.subTest(case=case["id"]):
                result = policy.evaluate_dialogue(case)
                violation_codes = {violation["code"] for violation in result["violations"]}
                self.assertTrue(set(case["expected_violations"]).issubset(violation_codes))


if __name__ == "__main__":
    unittest.main()
