"""Tests for selective undo execution."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.file_service import FileService
from core.undo_manager import UndoManager
from utils.history_manager import Action, HistoryManager


class UndoManagerTests(unittest.TestCase):
    def test_undo_selected_move_action_restores_file_and_removes_history_record(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source_file = root / "source.txt"
            destination_dir = root / "Sorted"
            destination_file = destination_dir / "source.txt"
            history_path = root / "history.json"

            source_file.write_text("sample content", encoding="utf-8")
            destination_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source_file), str(destination_file))

            history = HistoryManager(history_path=str(history_path))
            action = Action("move", str(source_file), str(destination_file), "success")
            action.id = "move-action-1"
            self.assertTrue(history.add_action(action))

            manager = UndoManager(history, FileService())
            success, message = manager.undo_action("move-action-1")

            self.assertTrue(success, message)
            self.assertEqual(
                message,
                "Undo action Success: Moved source.txt -> Sorted",
            )
            self.assertTrue(source_file.exists())
            self.assertFalse(destination_file.exists())
            self.assertIsNone(history.get_action_by_id("move-action-1"))
            self.assertEqual(len(history.history), 0)


if __name__ == "__main__":
    unittest.main()
