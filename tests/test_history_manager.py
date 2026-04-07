"""Tests for targeted history lookup and removal."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from utils.history_manager import Action, HistoryManager


class HistoryManagerTests(unittest.TestCase):
    def test_lookup_and_remove_action_by_id(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            history_path = Path(temp_dir) / "history.json"
            manager = HistoryManager(history_path=str(history_path))

            first_action = Action("move", "source-a.txt", "dest-a.txt", "success")
            second_action = Action("move", "source-b.txt", "dest-b.txt", "success")
            first_action.id = "action-a"
            second_action.id = "action-b"

            self.assertTrue(manager.add_action(first_action))
            self.assertTrue(manager.add_action(second_action))

            found = manager.get_action_by_id("action-b")
            self.assertIsNotNone(found)
            assert found is not None
            self.assertEqual(found.source_path, "source-b.txt")
            self.assertTrue(manager.is_action_undoable(found))

            self.assertTrue(manager.remove_action_by_id("action-b"))
            self.assertIsNone(manager.get_action_by_id("action-b"))
            self.assertEqual(len(manager.history), 1)
            self.assertEqual(manager.history[0].id, "action-a")

    def test_non_success_actions_are_not_undoable(self):
        action = Action("move", "source.txt", "dest.txt", "unknown")
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = HistoryManager(history_path=str(Path(temp_dir) / "history.json"))

            self.assertFalse(manager.is_action_undoable(action))


if __name__ == "__main__":
    unittest.main()
