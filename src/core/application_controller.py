"""
Application orchestrator that coordinates monitoring, sorting, and undo operations.
"""

from __future__ import annotations

import logging
import queue
import threading
from pathlib import Path
from typing import Optional

from core.interfaces import SmartSortView
from core.log_events import LogEntry, normalize_log_entry
from core.sorting_service import SortingService
from core.undo_manager import UndoManager
from core.watcher import DirectoryWatcher
from utils.config_manager import ConfigManager
from utils.exception_handler import handle_errors
from utils.safety_checks import SafetyChecks
from utils.validators import Validators

logger = logging.getLogger(__name__)


class ApplicationController:
    """Coordinates app workflows independently from the concrete UI toolkit."""

    def __init__(
        self,
        view: SmartSortView,
        config_manager: ConfigManager,
        sorting_service: SortingService,
        undo_manager: UndoManager,
    ) -> None:
        self.view = view
        self.config = config_manager
        self.sorting = sorting_service
        self.undo = undo_manager
        self.history_dialog = None
        self._sort_lock = threading.Lock()
        self._sort_thread: Optional[threading.Thread] = None

        self.watcher: Optional[DirectoryWatcher] = None
        self._monitor_queue: queue.Queue[str] = queue.Queue()
        self._monitor_pending: set[str] = set()
        self._monitor_pending_lock = threading.Lock()
        self._monitor_stop_event = threading.Event()
        self._monitor_worker: Optional[threading.Thread] = None
        self._monitoring_session_stats = self._create_monitoring_stats()

        self.sorting.on_progress = self._on_sort_progress

    def _create_monitoring_stats(self) -> dict[str, int]:
        return {"moved": 0, "failed": 0, "skipped": 0}

    def initialize(self) -> None:
        """Initialize view bindings and startup state."""
        self.view.register_handlers(
            on_select_folder=self.on_select_folder,
            on_start_monitoring=self.on_start_monitoring,
            on_stop_monitoring=self.on_stop_monitoring,
            on_run_now=self.on_run_now,
            on_settings=self.on_settings,
            on_view_logs=self.on_view_logs,
        )

        last_folder = self.config.get("monitoring.target_directory", "")
        if last_folder:
            self.view.set_folder_path(last_folder)

        self._log("SmartSort started")

        if self.config.get("application.auto_start", False) and last_folder:
            self.on_start_monitoring()

    def on_select_folder(self) -> None:
        """UI callback set externally by the app shell to keep this controller toolkit-agnostic."""
        # The app shell is expected to call set_selected_folder after user picks a folder.
        self._log("Use folder picker from app shell to set target directory.")

    def set_selected_folder(self, folder_path: str) -> None:
        """Apply selected folder path from UI shell."""
        if not folder_path:
            return

        valid, message = Validators.validate_directory_path(folder_path)
        if not valid:
            self._log(f"Invalid folder: {message}")
            return

        safe, warning = SafetyChecks.check_destination_safety(folder_path)
        if not safe:
            self._log(f"Folder blocked by safety checks: {warning}")
            return

        self.config.set("monitoring.target_directory", folder_path)
        self.config.save_config()
        self.view.set_folder_path(folder_path)
        self._log(f"Folder selected: {folder_path}")

    @handle_errors(default_return=None)
    def on_start_monitoring(self) -> None:
        folder = self.config.get("monitoring.target_directory", "")
        valid, message = Validators.validate_directory_path(folder)
        if not valid:
            self._log(f"Please select a valid folder first: {message}")
            self.view.set_monitoring_status(False)
            return

        safe, warning = SafetyChecks.check_destination_safety(folder)
        if not safe:
            self._log(f"Monitoring blocked: {warning}")
            self.view.set_monitoring_status(False)
            return

        debounce = float(self.config.get("monitoring.debounce_timeout_seconds", 2))
        recursive = bool(self.config.get("monitoring.recursive", False))

        self._stop_monitoring_session(wait_for_queue=True)
        self._reset_monitoring_session()

        self._log("Monitoring started.")

        self.config.set("monitoring.enabled", True)
        self.config.save_config()

        self.view.set_monitoring_status(True)
        self._start_monitoring_worker()

        self.watcher = DirectoryWatcher(
            watch_directory=folder,
            on_file_created=self._enqueue_monitoring_file,
            on_file_deleted=None,
            recursive=recursive,
            debounce_time=debounce,
        )

        if not self.watcher.start_watching():
            self._stop_monitoring_worker(wait_for_queue=True)
            self.config.set("monitoring.enabled", False)
            self.config.save_config()
            self._log("Failed to start monitoring.")
            self.view.set_monitoring_status(False)
            return

        self._enqueue_existing_files(folder)

    def on_stop_monitoring(self) -> None:
        self._stop_monitoring_session(wait_for_queue=True)

        self.config.set("monitoring.enabled", False)
        self.config.save_config()

        self.view.set_monitoring_status(False)
        self._log(self._format_monitoring_summary())

    @handle_errors(default_return=None)
    def on_run_now(self) -> None:
        folder = self.config.get("monitoring.target_directory", "")
        valid, message = Validators.validate_directory_path(folder)
        if not valid:
            self._log(f"Please select a valid folder first: {message}")
            return

        safe, warning = SafetyChecks.check_destination_safety(folder)
        if not safe:
            self._log(f"Manual sort blocked: {warning}")
            return

        if not self._start_background_sort():
            return

        self._log("Running manual sort in the background...")

    def on_settings(self) -> None:
        # The app shell owns rendering settings UI and should call apply_settings().
        self._log("Open settings from app shell.")

    @handle_errors(default_return=None)
    def apply_settings(self, config_data: dict) -> None:
        """Apply updated config from settings dialog."""
        valid, message = Validators.validate_config_structure(config_data)
        if not valid:
            self._log(f"Settings rejected: {message}")
            return

        monitor_dir = config_data.get("monitoring", {}).get("target_directory", "")
        if monitor_dir:
            safe, warning = SafetyChecks.check_destination_safety(monitor_dir)
            if not safe:
                self._log(f"Settings rejected: target directory blocked ({warning})")
                return

        self.config.config = config_data
        if not self.config.save_config():
            self._log("Failed to save settings.")
            return
        self._log("Settings saved.")

    def on_history_entry_clicked(self, entry: LogEntry) -> None:
        """Request undo confirmation for a selected history entry."""
        if not entry.undoable or not entry.action_id:
            self._log(f"Selected history item is not undoable: {entry.message}")
            return

        description = self.undo.get_action_description(entry.action_id) or entry.message
        self.view.prompt_undo_confirmation(description, lambda: self._execute_undo(entry.action_id))

    def _execute_undo(self, action_id: str) -> None:
        """Execute the undo operation after user confirms."""
        success, message = self.undo.undo_action(action_id)
        if success:
            self._log(message)
            self._refresh_history_dialog()
            return

        self._log(message)

    def on_view_logs(self) -> None:
        """Show the log viewer dialog with recent actions."""
        log_entries = self.undo.get_undo_history(limit=50)
        if not log_entries:
            log_entries = [LogEntry.from_text("No actions recorded yet.")]
        if self.history_dialog is not None and getattr(self.history_dialog, "is_open", lambda: False)():
            self.history_dialog.refresh(log_entries)
            return

        self.history_dialog = self.view.show_log_viewer(log_entries, self.on_history_entry_clicked)

    def shutdown(self) -> None:
        """Gracefully stop background services before app exit."""
        self._stop_monitoring_session(wait_for_queue=True)

    def _run_sort_pass(self) -> None:
        folder = self.config.get("monitoring.target_directory", "")
        if not self._is_valid_target(folder):
            return

        self.sorting.sort_directory(folder)

    def _start_background_sort(self) -> bool:
        with self._sort_lock:
            if self._sort_thread is not None and self._sort_thread.is_alive():
                self._log("Sorting is already in progress.")
                return False

            self._sort_thread = threading.Thread(
                target=self._run_background_sort,
                name="SmartSortSortWorker",
                daemon=True,
            )
            self._sort_thread.start()
            return True

    def _run_background_sort(self) -> None:
        try:
            self._run_sort_pass()
        except Exception as exc:
            logger.error(f"Background sort failed: {exc}")
            self._log(f"Sorting failed: {exc}")
        finally:
            with self._sort_lock:
                self._sort_thread = None

    def _enqueue_monitoring_file(self, file_path: str) -> None:
        if self._monitor_stop_event.is_set():
            return

        folder = self.config.get("monitoring.target_directory", "")
        if not self._is_valid_target(folder):
            return

        try:
            root = Path(folder)
            candidate = Path(file_path)
            if self._is_inside_category_folder(candidate, root):
                return
        except Exception as exc:
            logger.error(f"Failed queuing watcher event for {file_path}: {exc}")
            return

        with self._monitor_pending_lock:
            if file_path in self._monitor_pending:
                return
            self._monitor_pending.add(file_path)

        self._monitor_queue.put(file_path)

    def _on_file_deleted(self, file_path: str) -> None:
        logger.debug(f"File removed during monitoring: {Path(file_path).name}")

    def _on_sort_progress(self, message: object) -> None:
        self._log(message)

    def _stop_watcher_if_running(self) -> None:
        if self.watcher and self.watcher.is_active():
            self.watcher.stop_watching()
        self.watcher = None

    def _start_monitoring_worker(self) -> None:
        self._monitor_stop_event.clear()
        self._monitor_worker = threading.Thread(
            target=self._run_monitoring_worker,
            name="SmartSortMonitorWorker",
            daemon=True,
        )
        self._monitor_worker.start()

    def _stop_monitoring_worker(self, wait_for_queue: bool = True) -> None:
        self._monitor_stop_event.set()

        worker = self._monitor_worker
        if wait_for_queue and worker is not None and worker.is_alive() and worker is not threading.current_thread():
            worker.join(timeout=5)

        if worker is not None and not worker.is_alive():
            self._monitor_worker = None

    def _stop_monitoring_session(self, wait_for_queue: bool = True) -> None:
        self._stop_watcher_if_running()
        self._stop_monitoring_worker(wait_for_queue=wait_for_queue)

    def _reset_monitoring_session(self) -> None:
        self._monitor_queue = queue.Queue()
        with self._monitor_pending_lock:
            self._monitor_pending.clear()
        self._monitoring_session_stats = self._create_monitoring_stats()

    def _run_monitoring_worker(self) -> None:
        while True:
            if self._monitor_stop_event.is_set() and self._monitor_queue.empty():
                break

            try:
                file_path = self._monitor_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            try:
                self._process_monitoring_file(file_path)
            finally:
                with self._monitor_pending_lock:
                    self._monitor_pending.discard(file_path)
                self._monitor_queue.task_done()

        if threading.current_thread() is self._monitor_worker:
            self._monitor_worker = None

    def _process_monitoring_file(self, file_path: str) -> None:
        folder = self.config.get("monitoring.target_directory", "")
        if not self._is_valid_target(folder):
            self._monitoring_session_stats["skipped"] += 1
            self._log(f"Skipped {Path(file_path).name} -> monitoring. Reason: invalid target")
            return

        try:
            root = Path(folder)
            candidate = Path(file_path)
            if self._is_inside_category_folder(candidate, root):
                self._monitoring_session_stats["skipped"] += 1
                self._log(
                    f"Skipped {candidate.name} -> {candidate.parent.name or 'categorized folder'}. "
                    "Reason: already in category folder"
                )
                return

            sorted_ok, failed_ok, _ = self.sorting.sort_file(file_path, str(root))
            if sorted_ok:
                self._monitoring_session_stats["moved"] += 1
            elif failed_ok:
                self._monitoring_session_stats["failed"] += 1
            else:
                self._monitoring_session_stats["skipped"] += 1
        except Exception as exc:
            logger.error(f"Failed processing monitoring file {file_path}: {exc}")
            self._monitoring_session_stats["failed"] += 1
            self._log(f"Failed {Path(file_path).name} -> monitoring. Reason: {exc}")

    def _enqueue_existing_files(self, folder: str) -> None:
        root = Path(folder)
        try:
            files = sorted(
                (
                    entry
                    for entry in root.iterdir()
                    if entry.is_file() and not self._is_inside_category_folder(entry, root)
                ),
                key=lambda path: path.name.lower(),
            )
        except Exception as exc:
            logger.error(f"Failed to scan monitoring folder {folder}: {exc}")
            return

        for file_path in files:
            self._enqueue_monitoring_file(str(file_path))

    def _is_inside_category_folder(self, path: Path, root: Path) -> bool:
        categories = set(self.sorting.rule_engine.get_all_categories())
        try:
            relative_parts = path.relative_to(root).parts
        except ValueError:
            relative_parts = path.parts

        return any(part in categories for part in relative_parts[:-1]) or path.parent.name in categories

    def _format_monitoring_summary(self) -> str:
        moved = self._monitoring_session_stats["moved"]
        failed = self._monitoring_session_stats["failed"]
        skipped = self._monitoring_session_stats["skipped"]
        processed = moved + failed + skipped
        return (
            "Monitoring Summary:\n"
            f"Processed: {processed}\n"
            f"Moved: {moved}\n"
            f"Failed: {failed}\n"
            f"Skipped: {skipped}"
        )

    def _is_valid_target(self, folder: str) -> bool:
        valid, _ = Validators.validate_directory_path(folder)
        if not valid:
            return False

        safe, _ = SafetyChecks.check_destination_safety(folder)
        return safe

    def _log(self, message: object) -> None:
        entry = normalize_log_entry(message)
        try:
            self.view.dispatch_to_ui(lambda: self.view.add_log_entry(entry))
        except Exception as exc:
            logger.debug(f"Skipping UI log dispatch: {exc}")

    def _refresh_history_dialog(self) -> None:
        if self.history_dialog is None:
            return

        if getattr(self.history_dialog, "is_open", lambda: False)():
            self.history_dialog.refresh(self.undo.get_undo_history(limit=50))
            return

        self.history_dialog = None
