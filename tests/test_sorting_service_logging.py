"""Tests for sort-pass logging output."""

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.sorting_service import SortingService


class FakeRuleEngine:
    def get_all_categories(self):
        return ["Documents", "Images"]

    def categorize_file(self, filename: str):
        lower_name = filename.lower()
        if lower_name.endswith(".txt"):
            return "Documents"
        if lower_name.endswith(".png"):
            return "Images"
        return None


class FakeFileService:
    def create_directory(self, path: str) -> bool:
        os.makedirs(path, exist_ok=True)
        return True

    def move_file(self, source: str, destination: str):
        if Path(source).name == "fail.txt":
            return False, "simulated failure"

        shutil.move(source, destination)
        return True, destination


class FakeHistoryManager:
    def log_file_move(self, source_path: str, destination_path: str, status: str) -> None:
        return None


class SortingServiceLoggingTests(unittest.TestCase):
    def test_sort_directory_emits_numbered_progress_and_summary(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "alpha.txt").write_text("alpha", encoding="utf-8")
            (root / "beta.png").write_text("beta", encoding="utf-8")
            (root / "fail.txt").write_text("fail", encoding="utf-8")

            service = SortingService(
                rule_engine=FakeRuleEngine(),
                file_service=FakeFileService(),
                history_manager=FakeHistoryManager(),
            )

            emitted_entries = []
            service.on_progress = emitted_entries.append

            total, moved, failed = service.sort_directory(str(root))

            self.assertEqual((total, moved, failed), (3, 2, 1))
            self.assertEqual(len(emitted_entries), 5)

            self.assertEqual(emitted_entries[0].message, "Detected 3 files to sort.")
            self.assertEqual(emitted_entries[1].message, "1) Moved **alpha.txt** -> **Documents**")
            self.assertEqual(emitted_entries[2].message, "2) Moved **beta.png** -> **Images**")
            self.assertEqual(
                emitted_entries[3].message,
                "3) Failed **fail.txt** -> **Documents**. Reason: simulated failure",
            )
            self.assertEqual(
                emitted_entries[4].message,
                "Sorting Summary:\n**1** files added in **Documents**\n**1** files added in **Images**\n**1** files failed to get sorted",
            )


if __name__ == "__main__":
    unittest.main()