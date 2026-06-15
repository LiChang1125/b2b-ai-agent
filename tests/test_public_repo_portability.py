from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PublicRepoPortabilityTests(unittest.TestCase):
    def test_docs_do_not_reference_private_local_paths(self):
        forbidden_patterns = [
            re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/]+"),
            re.compile(r"[\\/]\.codex[\\/]skills[\\/]\.system"),
        ]
        text_files = [
            *ROOT.glob("*.md"),
            *ROOT.glob("docs/**/*.md"),
            *ROOT.glob("b2b-sales-agent/**/*.md"),
        ]

        offenders = []
        for path in text_files:
            content = path.read_text(encoding="utf-8")
            for pattern in forbidden_patterns:
                if pattern.search(content):
                    offenders.append(f"{path.relative_to(ROOT)} contains {pattern.pattern}")

        self.assertEqual(offenders, [])

    def test_repository_includes_portable_skill_validator(self):
        validator = ROOT / "scripts" / "validate_skill.py"
        self.assertTrue(validator.exists())

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("python scripts/validate_skill.py .\\b2b-sales-agent", readme)


if __name__ == "__main__":
    unittest.main()
