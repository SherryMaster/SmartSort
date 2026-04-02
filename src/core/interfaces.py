"""
Core interfaces for decoupling business logic from UI implementations.
"""

from __future__ import annotations

from typing import Any, Callable, Protocol, Sequence


class SmartSortView(Protocol):
    """UI contract used by the application controller."""

    def register_handlers(
        self,
        on_select_folder: Callable[[], None],
        on_start_monitoring: Callable[[], None],
        on_stop_monitoring: Callable[[], None],
        on_run_now: Callable[[], None],
        on_settings: Callable[[], None],
        on_undo: Callable[[], None],
        on_view_logs: Callable[[], None],
    ) -> None:
        """Bind UI actions to controller handlers."""

    def set_folder_path(self, folder_path: str) -> None:
        """Render the selected folder path."""

    def set_monitoring_status(self, active: bool) -> None:
        """Render monitoring status."""

    def add_log_entry(self, message: Any) -> None:
        """Append an activity line to the UI log."""

    def enable_undo_button(self, enable: bool = True) -> None:
        """Enable or disable the undo action."""

    def prompt_undo_confirmation(self, action_description: str, on_confirm: Callable[[], None]) -> None:
        """Show undo confirmation dialog with action description and confirm callback."""

    def show_log_viewer(self, log_entries: Sequence[Any]) -> None:
        """Show log viewer dialog with a list of log entries."""

    def dispatch_to_ui(self, callback: Callable[[], None]) -> None:
        """Marshal a callback onto the UI thread."""