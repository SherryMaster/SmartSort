"""Tests for structured activity log parsing and formatting."""

import sys
import unittest
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.log_events import LogEntry, normalize_log_entry


class ActivityLogMappingTests(unittest.TestCase):
    def test_success_text_maps_to_structured_entry(self):
        entry = LogEntry.from_text("SUCCESS: sherry.cdr -> CORAL files")

        self.assertEqual(entry.log_type, "success")
        self.assertEqual(entry.action_label, "SUCCESS")
        self.assertIn("Moved sherry.cdr to", entry.message)
        self.assertEqual(entry.filename, "sherry.cdr")

    def test_undo_text_maps_to_undo_entry(self):
        entry = LogEntry.from_text(
            "Undid move: restored test1.txt from Desktop\\test export"
        )

        self.assertEqual(entry.log_type, "undo")
        self.assertEqual(entry.action_label, "UNDO")
        self.assertIn("Restored test1.txt to", entry.message)

    def test_history_record_uses_display_timestamp(self):
        entry = LogEntry.from_history_record(
            {
                "timestamp": "2026-04-02T14:20:05",
                "action_type": "move",
                "source_path": r"C:\Users\Sherry\Desktop\test1.txt",
                "destination_path": r"C:\Users\Sherry\Desktop\test export\test1.txt",
                "status": "success",
            }
        )

        self.assertEqual(entry.display_timestamp, "14:20:05")
        self.assertEqual(entry.action_label, "SUCCESS")
        self.assertEqual(entry.log_type, "success")

    def test_long_paths_are_truncated_visually(self):
        entry = LogEntry.from_text(
            r"SUCCESS: report.csv -> C:\Users\Sherry\Documents\SmartSort\Very Long Output Folder\Archive\report.csv"
        )

        self.assertIn("report.csv", entry.message)
        self.assertIn("...", entry.message)

    def test_normalize_log_entry_passes_through_structured_entries(self):
        entry = LogEntry(
            timestamp=datetime.now(),
            log_type="info",
            action_label="INFO",
            message="SmartSort started",
        )

        normalized = normalize_log_entry(entry)
        self.assertIs(normalized, entry)


if __name__ == "__main__":
    unittest.main()