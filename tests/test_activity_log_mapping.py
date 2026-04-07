"""Tests for structured activity log parsing and formatting."""

import sys
import unittest
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.log_events import LogEntry, normalize_log_entry


class ActivityLogMappingTests(unittest.TestCase):
    def test_success_text_maps_to_structured_entry(self):
        entry = LogEntry.from_text("1) Moved sherry.cdr -> CORAL files")

        self.assertEqual(entry.log_type, "success")
        self.assertEqual(entry.action_label, "SUCCESS")
        self.assertEqual(entry.message, "1) Moved **sherry.cdr** -> **CORAL files**")
        self.assertEqual(entry.filename, "sherry.cdr")

    def test_sort_start_text_maps_to_monitoring_entry(self):
        entry = LogEntry.from_text("Detected 14 files to sort.")

        self.assertEqual(entry.log_type, "monitoring")
        self.assertEqual(entry.action_label, "MONITOR")
        self.assertEqual(entry.message, "Detected 14 files to sort.")

    def test_sort_summary_text_maps_to_multi_line_entry(self):
        entry = LogEntry.from_text(
            "Sorting Summary:\n"
            "3 files added in Documents\n"
            "2 files added in Images\n"
            "1 files failed to get sorted\n"
            "2 files skipped"
        )

        self.assertEqual(entry.log_type, "monitoring")
        self.assertEqual(entry.action_label, "MONITOR")
        self.assertIn("Sorting Summary:", entry.message)
        self.assertIn("**3** files added in **Documents**", entry.message)
        self.assertIn("**2** files added in **Images**", entry.message)
        self.assertIn("**1** files failed to get sorted", entry.message)
        self.assertIn("**2** files skipped", entry.message)

    def test_skipped_text_maps_to_skipped_entry(self):
        entry = LogEntry.from_text("3) Skipped draft.tmp -> no matching rule")

        self.assertEqual(entry.log_type, "skipped")
        self.assertEqual(entry.action_label, "SKIPPED")
        self.assertEqual(entry.message, "3) Skipped **draft.tmp** -> **no matching rule**")

    def test_monitoring_summary_text_maps_to_multi_line_entry(self):
        entry = LogEntry.from_text(
            "Monitoring Summary:\n"
            "Processed: 5\n"
            "Moved: 3\n"
            "Failed: 1\n"
            "Skipped: 1"
        )

        self.assertEqual(entry.log_type, "monitoring")
        self.assertEqual(entry.action_label, "MONITOR")
        self.assertIn("Monitoring Summary:", entry.message)
        self.assertIn("Processed: **5**", entry.message)
        self.assertIn("Moved: **3**", entry.message)
        self.assertIn("Failed: **1**", entry.message)
        self.assertIn("Skipped: **1**", entry.message)

    def test_sort_summary_omits_failed_line_when_absent(self):
        entry = LogEntry.from_text(
            "Sorting Summary:\n"
            "4 files added in Documents"
        )

        self.assertNotIn("failed to get sorted", entry.message.lower())

    def test_undo_text_maps_to_undo_entry(self):
        entry = LogEntry.from_text(
            "Undo action Success: Moved test1.txt -> Desktop\\test export"
        )

        self.assertEqual(entry.log_type, "undo")
        self.assertEqual(entry.action_label, "UNDO")
        self.assertEqual(entry.message, "Undo action Success: Moved test1.txt -> Desktop\\test export")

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
        self.assertEqual(entry.message, "Moved **test1.txt** -> **test export**")

    def test_long_paths_are_truncated_visually(self):
        entry = LogEntry.from_text(
            r"SUCCESS: report.csv -> C:\Users\Sherry\Documents\SmartSort\Very Long Output Folder\Archive\report.csv"
        )

        self.assertIn("report.csv", entry.message)
        self.assertIn("Archive", entry.message)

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