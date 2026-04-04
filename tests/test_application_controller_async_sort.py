"""Tests for asynchronous manual sorting behavior."""

from __future__ import annotations

import tempfile
import threading
import time
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from core.application_controller import ApplicationController


class FakeConfigManager:
    def __init__(self, values: dict[str, object]) -> None:
        self.values = values

    def get(self, key: str, default=None):
        return self.values.get(key, default)

    def set(self, key: str, value) -> None:
        self.values[key] = value

    def save_config(self) -> bool:
        return True


class FakeUndoManager:
    def get_undo_history(self, limit: int = 50):
        return []

    def get_action_description(self, action_id: str):
        return None

    def undo_action(self, action_id: str):
        return False, "Undo not supported"


class SlowSortingService:
    def __init__(self) -> None:
        self.on_progress = None
        self.started = threading.Event()
        self.release = threading.Event()
        self.completed = threading.Event()
        self.calls: list[str] = []
        self.rule_engine = type("RuleEngine", (), {"get_all_categories": lambda self: []})()

    def sort_directory(self, directory: str):
        self.calls.append(directory)
        self.started.set()

        if self.on_progress:
            self.on_progress("Detected 2 files to sort.")

        self.release.wait(timeout=2)

        if self.on_progress:
            self.on_progress("1) Moved file.txt -> Documents")

        self.completed.set()
        return (2, 1, 0)

    def sort_file(self, file_path: str, base_directory: str | None = None):
        return False, False, None


class RealtimeSortingService:
    def __init__(self) -> None:
        self.on_progress = None
        self.call_started = threading.Event()
        self.second_call_started = threading.Event()
        self.release = threading.Event()
        self.completed = threading.Event()
        self.calls: list[str] = []
        self.rule_engine = type("RuleEngine", (), {"get_all_categories": lambda self: ["Documents"]})()

    def sort_directory(self, directory: str):
        return (0, 0, 0)

    def sort_file(self, file_path: str, base_directory: str | None = None):
        name = Path(file_path).name
        self.calls.append(name)

        if len(self.calls) == 1:
            self.call_started.set()
        elif len(self.calls) == 2:
            self.second_call_started.set()

        self.release.wait(timeout=2)

        if self.on_progress:
            self.on_progress(f"Moved {name} -> Documents")

        if len(self.calls) >= 2:
            self.completed.set()

        return True, False, "Documents"


class FakeDirectoryWatcher:
    instances: list["FakeDirectoryWatcher"] = []

    def __init__(
        self,
        watch_directory: str,
        on_file_created,
        on_file_deleted=None,
        recursive: bool = False,
        debounce_time: float = 2.0,
    ) -> None:
        self.watch_directory = watch_directory
        self.on_file_created = on_file_created
        self.on_file_deleted = on_file_deleted
        self.recursive = recursive
        self.debounce_time = debounce_time
        self.started = False
        self.stopped = False
        FakeDirectoryWatcher.instances.append(self)

    def start_watching(self) -> bool:
        self.started = True
        return True

    def stop_watching(self) -> bool:
        self.stopped = True
        return True

    def is_active(self) -> bool:
        return self.started and not self.stopped

    def emit_created(self, file_path: str) -> None:
        self.on_file_created(file_path)


class FakeView:
    def __init__(self) -> None:
        self.logged_entries = []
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
        return None

    def show_log_viewer(self, log_entries, on_row_click=None):
        return None

    def dispatch_to_ui(self, callback) -> None:
        self.dispatched.append(callback)
        callback()


class ApplicationControllerAsyncSortTests(unittest.TestCase):
    def test_manual_sort_runs_in_background(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "file.txt").write_text("example", encoding="utf-8")

            view = FakeView()
            sorting_service = SlowSortingService()
            controller = ApplicationController(
                view=view,
                config_manager=FakeConfigManager({"monitoring.target_directory": str(root)}),
                sorting_service=sorting_service,
                undo_manager=FakeUndoManager(),
            )

            start = time.perf_counter()
            controller.on_run_now()
            elapsed = time.perf_counter() - start

            self.assertLess(elapsed, 0.2)
            self.assertTrue(sorting_service.started.wait(timeout=0.5))

            self.assertTrue(any(entry.message == "Running manual sort..." for entry in view.logged_entries))
            self.assertTrue(any(entry.message == "Detected 2 files to sort." for entry in view.logged_entries))

            worker = controller._sort_thread
            self.assertIsNotNone(worker)
            self.assertTrue(worker.is_alive())

            sorting_service.release.set()
            self.assertTrue(sorting_service.completed.wait(timeout=0.5))
            worker.join(timeout=1)

            self.assertTrue(any(entry.filename == "file.txt" and entry.log_type == "success" for entry in view.logged_entries))

    def test_monitoring_processes_existing_and_incoming_files_realtime(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "seed.txt").write_text("seed", encoding="utf-8")

            FakeDirectoryWatcher.instances = []
            view = FakeView()
            sorting_service = RealtimeSortingService()
            controller = ApplicationController(
                view=view,
                config_manager=FakeConfigManager({"monitoring.target_directory": str(root)}),
                sorting_service=sorting_service,
                undo_manager=FakeUndoManager(),
            )

            with patch("core.application_controller.DirectoryWatcher", FakeDirectoryWatcher):
                controller.on_start_monitoring()

                self.assertTrue(sorting_service.call_started.wait(timeout=1))
                self.assertEqual(view.logged_entries[0].message, "Monitoring started.")
                self.assertFalse(any("Detected" in entry.message for entry in view.logged_entries))

                watcher = FakeDirectoryWatcher.instances[-1]
                (root / "incoming.txt").write_text("incoming", encoding="utf-8")
                watcher.emit_created(str(root / "incoming.txt"))
                watcher.emit_created(str(root / "incoming.txt"))

                sorting_service.release.set()

                self.assertTrue(sorting_service.second_call_started.wait(timeout=1))
                self.assertTrue(sorting_service.completed.wait(timeout=1))
                self.assertEqual(sorting_service.calls.count("incoming.txt"), 1)

                controller.on_stop_monitoring()

            self.assertTrue(any(entry.message == "Moved **seed.txt** -> **Documents**" for entry in view.logged_entries))
            self.assertTrue(any(entry.message == "Moved **incoming.txt** -> **Documents**" for entry in view.logged_entries))
            self.assertEqual(
                view.logged_entries[-1].message,
                "Monitoring Summary:\nProcessed: **2**\nMoved: **2**\nFailed: **0**\nSkipped: **0**",
            )


if __name__ == "__main__":
    unittest.main()