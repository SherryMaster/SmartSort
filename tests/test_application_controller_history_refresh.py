"""Tests for refreshing the open history dialog after selective undo."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.application_controller import ApplicationController
from core.log_events import LogEntry


class FakeConfigManager:
    def __init__(self) -> None:
        self.config = {}

    def get(self, key: str, default=None):
        return default

    def set(self, key: str, value) -> None:
        self.config[key] = value

    def save_config(self) -> bool:
        return True


class FakeSortingService:
    def __init__(self) -> None:
        self.on_progress = None

    def sort_directory(self, directory: str):
        return (0, 0, 0)

    def sort_file(self, file_path: str, base_directory: str | None = None):
        return False, False, None


class FakeUndoManager:
    def __init__(self) -> None:
        self.undo_result = (True, "Undo complete")
        self.calls: list[str] = []
        self.history_records = [
            {
                "id": "action-1",
                "timestamp": "2026-04-04T12:00:00",
                "action_type": "move",
                "source_path": r"C:\\Temp\\source.txt",
                "destination_path": r"C:\\Temp\\Sorted\\source.txt",
                "status": "success",
            }
        ]

    def get_undo_history(self, limit: int = 50):
        return list(self.history_records[:limit])

    def get_action_description(self, action_id: str):
        return f"Action {action_id}"

    def undo_action(self, action_id: str):
        self.calls.append(action_id)
        return self.undo_result


class FakeHistoryDialog:
    def __init__(self) -> None:
        self.refresh_calls: list[list[object]] = []
        self.open = True

    def is_open(self) -> bool:
        return self.open

    def refresh(self, log_entries):
        self.refresh_calls.append(list(log_entries))


class FakeView:
    def __init__(self) -> None:
        self.logged_entries = []
        self.prompt_calls = []
        self.history_dialog = None
        self.dispatched = []

    def register_handlers(self, **handlers) -> None:
        self.handlers = handlers

    def set_folder_path(self, folder_path: str) -> None:
        self.folder_path = folder_path

    def set_monitoring_status(self, active: bool) -> None:
        self.monitoring_active = active

    def add_log_entry(self, entry) -> None:
        self.logged_entries.append(entry)

    def prompt_undo_confirmation(self, action_description: str, on_confirm):
        self.prompt_calls.append((action_description, on_confirm))

    def show_log_viewer(self, log_entries, on_row_click=None):
        self.history_dialog = FakeHistoryDialog()
        self.history_dialog.refresh(log_entries)
        return self.history_dialog

    def dispatch_to_ui(self, callback) -> None:
        self.dispatched.append(callback)
        callback()


class ApplicationControllerHistoryRefreshTests(unittest.TestCase):
    def test_successful_undo_refreshes_open_history_dialog(self):
        view = FakeView()
        controller = ApplicationController(
            view=view,
            config_manager=FakeConfigManager(),
            sorting_service=FakeSortingService(),
            undo_manager=FakeUndoManager(),
        )

        controller.history_dialog = FakeHistoryDialog()
        controller._execute_undo("action-1")

        self.assertEqual(controller.undo.calls, ["action-1"])
        self.assertEqual(len(controller.history_dialog.refresh_calls), 1)
        self.assertIsInstance(controller.history_dialog.refresh_calls[0][0], dict)
        self.assertTrue(any(isinstance(entry, LogEntry) and entry.message == "Undo complete" for entry in view.logged_entries))


if __name__ == "__main__":
    unittest.main()
