"""Tests for custom sorting rule priority and validation."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.rule_engine import RuleEngine
from utils.validators import Validators


class CustomRuleValidationTests(unittest.TestCase):
    def test_rule_requires_filename_or_extension(self):
        valid, message, _ = Validators.validate_custom_rule_entry(
            {
                "filename_contains": "",
                "extension": "",
                "target_directory": "CV Files",
            }
        )
        self.assertFalse(valid)
        self.assertIn("At least one", message)

    def test_extension_normalization_accepts_dot_prefix(self):
        valid, _, normalized = Validators.validate_custom_rule_entry(
            {
                "filename_contains": "_cv",
                "extension": ".CDR",
                "target_directory": "CV Files",
            }
        )
        self.assertTrue(valid)
        self.assertEqual(normalized["extension"], "cdr")

    def test_duplicate_rules_blocked(self):
        valid, message, _ = Validators.validate_custom_rules(
            [
                {
                    "filename_contains": "_cv",
                    "extension": "cdr",
                    "target_directory": "CV Files",
                },
                {
                    "filename_contains": "_cv",
                    "extension": ".cdr",
                    "target_directory": "cv files",
                },
            ]
        )
        self.assertFalse(valid)
        self.assertIn("duplicate", message.lower())


class CustomRulePriorityTests(unittest.TestCase):
    def setUp(self):
        self.engine = RuleEngine(
            default_categories={"Documents": ["pdf", "docx"]},
            custom_rules=[
                {
                    "filename_contains": "_cv",
                    "extension": "cdr",
                    "target_directory": "CV Files",
                },
                {
                    "filename_contains": "alska",
                    "extension": "",
                    "target_directory": "MAster",
                },
                {
                    "filename_contains": "_cv",
                    "extension": "",
                    "target_directory": "CV Docs",
                },
                {
                    "filename_contains": "",
                    "extension": "cdr",
                    "target_directory": "CDR Files",
                },
            ],
        )

    def test_filename_and_extension_has_highest_priority(self):
        category = self.engine.categorize_file("resume_cv.cdr")
        self.assertEqual(category, "CV Files")

    def test_filename_only_rule_beats_extension_only_rule(self):
        category = self.engine.categorize_file("resume_cv.ai")
        self.assertEqual(category, "CV Docs")

    def test_extension_only_rule_applies_when_no_filename_match(self):
        category = self.engine.categorize_file("brochure.cdr")
        self.assertEqual(category, "CDR Files")

    def test_filename_case_sensitive_behavior(self):
        category = self.engine.categorize_file("resume_CV.cdr")
        self.assertEqual(category, "CDR Files")

    def test_default_rules_are_fallback(self):
        category = self.engine.categorize_file("file.pdf")
        self.assertEqual(category, "Documents")


if __name__ == "__main__":
    unittest.main()
