"""Tests for ConfigManager default config generation and schema healing."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from utils.config_manager import ConfigManager


class ConfigManagerDefaultsTests(unittest.TestCase):
    def test_missing_config_creates_full_default_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"

            manager = ConfigManager(config_path=str(config_path))

            self.assertTrue(config_path.exists())
            self.assertIn("application", manager.config)
            self.assertIn("monitoring", manager.config)
            self.assertIn("scheduling", manager.config)
            self.assertIn("categories", manager.config)
            self.assertIn("safety", manager.config)
            self.assertIn("ui", manager.config)
            self.assertEqual(manager.config.get("custom_rules"), [])
            self.assertTrue(len(manager.config.get("categories", {})) > 0)

    def test_existing_partial_config_is_merged_with_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            config_path.write_text(
                json.dumps(
                    {
                        "monitoring": {"enabled": False, "target_directory": ""},
                        "categories": {},
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )

            manager = ConfigManager(config_path=str(config_path))

            self.assertIn("application", manager.config)
            self.assertIn("safety", manager.config)
            self.assertIn("ui", manager.config)
            self.assertIn("scheduling", manager.config)
            self.assertIn("custom_rules", manager.config)
            self.assertEqual(manager.config["custom_rules"], [])

            saved = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertIn("application", saved)
            self.assertIn("safety", saved)
            self.assertIn("ui", saved)
            self.assertIn("scheduling", saved)
            self.assertEqual(saved.get("custom_rules"), [])


if __name__ == "__main__":
    unittest.main()
