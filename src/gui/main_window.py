"""
Main Application Window - CustomTkinter based GUI.
"""

from pathlib import Path
import sys

import customtkinter as ctk
import logging
from typing import Callable, Sequence
import tkinter as tk

from PIL import Image

from gui.activity_log import ActivityLogList
from gui.dialogs import UndoConfirmDialog, LogViewerDialog
from gui.theme import COLORS, ICON_SIZE_BUTTON, IconManager

logger = logging.getLogger(__name__)


class MainWindow:
    """Main application window for SmartSort."""

    COLORS = COLORS

    def __init__(self, width: int = 900, height: int = 600) -> None:
        """Initialize the main window."""
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.window = ctk.CTk()
        self.window.title("SmartSort")
        self.window.geometry(f"{width}x{height}")
        self.window.minsize(980, 620)
        self.window.configure(fg_color=self.COLORS["bg"])
        self._logo_image = None
        self._window_icon_image: tk.PhotoImage | None = None
        self._load_logo_assets()

        self.on_select_folder: Callable | None = None
        self.on_start_monitoring: Callable | None = None
        self.on_stop_monitoring: Callable | None = None
        self.on_run_now: Callable | None = None
        self.on_settings: Callable | None = None
        self.on_undo: Callable | None = None
        self.on_view_logs: Callable | None = None

        self.monitoring_active = False
        self.icons = IconManager()
        self.start_monitor_icon = self.icons.get("play", size=ICON_SIZE_BUTTON)
        self.stop_monitor_icon = self.icons.get("square", size=ICON_SIZE_BUTTON)

        self._build_ui()

    def _load_logo_assets(self) -> None:
        """Load the SmartSort logo for the window icon and sidebar brand mark."""
        logo_path = Path(__file__).resolve().parents[2] / "assets" / "icons" / "SmartSortLogo.png"
        icon_path = logo_path.with_suffix(".ico")
        if not logo_path.exists():
            return

        try:
            logo_image = Image.open(logo_path).convert("RGBA")
            self._logo_image = ctk.CTkImage(light_image=logo_image, dark_image=logo_image, size=(72, 72))

            if sys.platform.startswith("win") and icon_path.exists():
                try:
                    self.window.iconbitmap(default=str(icon_path))
                except Exception as exc:
                    logger.warning("Unable to apply Windows icon bitmap from %s: %s", icon_path, exc)

            if not sys.platform.startswith("win"):
                self._window_icon_image = tk.PhotoImage(file=str(logo_path))
                self.window.iconphoto(True, self._window_icon_image)
        except Exception as exc:
            logger.warning("Unable to load SmartSort logo from %s: %s", logo_path, exc)

    def _build_ui(self):
        """Build the user interface."""
        shell = ctk.CTkFrame(self.window, fg_color="transparent")
        shell.pack(fill="both", expand=True, padx=20, pady=20)

        shell.grid_columnconfigure(0, weight=0)
        shell.grid_columnconfigure(1, weight=1)
        shell.grid_rowconfigure(0, weight=1)

        self._build_sidebar(shell)
        self._build_main_content(shell)

    def _build_sidebar(self, parent: ctk.CTkFrame) -> None:
        """Create left command panel."""
        sidebar = ctk.CTkFrame(
            parent,
            width=300,
            fg_color=self.COLORS["surface"],
            corner_radius=16,
            border_width=1,
            border_color="#D9E0E7",
        )
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        sidebar.pack_propagate(False)

        brand_row = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand_row.pack(fill="x", anchor="w", padx=16, pady=(16, 8))

        if self._logo_image is not None:
            ctk.CTkLabel(
                brand_row,
                text="",
                image=self._logo_image,
            ).pack(side="left", padx=(0, 12))

        brand_text = ctk.CTkFrame(brand_row, fg_color="transparent")
        brand_text.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            brand_text,
            text="SmartSort",
            font=("Segoe UI", 24, "bold"),
            text_color=self.COLORS["text"],
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="Organize files with confidence.",
            font=("Segoe UI", 12),
            text_color=self.COLORS["muted"],
        ).pack(anchor="w", pady=(2, 0))

        folder_card = ctk.CTkFrame(
            sidebar,
            fg_color=self.COLORS["surface_alt"],
            corner_radius=12,
        )
        folder_card.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            folder_card,
            text="Target Folder",
            font=("Segoe UI", 11, "bold"),
            text_color=self.COLORS["muted"],
        ).pack(anchor="w", padx=12, pady=(10, 0))

        self.folder_label = ctk.CTkLabel(
            folder_card,
            text="No folder selected",
            wraplength=250,
            justify="left",
            anchor="w",
            font=("Consolas", 11),
            text_color=self.COLORS["text"],
        )
        self.folder_label.pack(fill="x", padx=12, pady=(6, 12))

        self.select_btn = ctk.CTkButton(
            sidebar,
            text="Choose Folder",
            image=self.icons.get("folder-open", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._on_select_folder_clicked,
            height=40,
            corner_radius=10,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
            font=("Segoe UI", 12, "bold"),
        )
        self.select_btn.pack(fill="x", padx=16, pady=(0, 14))

        self.monitor_btn = ctk.CTkButton(
            sidebar,
            text="Start Monitoring",
            image=self.start_monitor_icon,
            compound="left",
            command=self._on_monitor_toggled,
            height=40,
            corner_radius=10,
            fg_color=self.COLORS["success"],
            hover_color=self.COLORS["success_hover"],
            font=("Segoe UI", 12, "bold"),
        )
        self.monitor_btn.pack(fill="x", padx=16, pady=(0, 10))

        self.run_now_btn = ctk.CTkButton(
            sidebar,
            text="Run Sort Now",
            image=self.icons.get("zap", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._on_run_now_clicked,
            height=38,
            corner_radius=10,
            fg_color="#2E7D9A",
            hover_color="#235F75",
            font=("Segoe UI", 12),
        )
        self.run_now_btn.pack(fill="x", padx=16, pady=(0, 10))

        self.undo_btn = ctk.CTkButton(
            sidebar,
            text="Undo Last Action",
            image=self.icons.get("undo-2", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._on_undo_clicked,
            state="disabled",
            height=38,
            corner_radius=10,
            fg_color=self.COLORS["warning"],
            hover_color=self.COLORS["warning_hover"],
            font=("Segoe UI", 12),
        )
        self.undo_btn.pack(fill="x", padx=16, pady=(0, 14))

        self.view_logs_btn = ctk.CTkButton(
            sidebar,
            text="View History",
            image=self.icons.get("history", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._on_view_logs_clicked,
            height=38,
            corner_radius=10,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            font=("Segoe UI", 12),
        )
        self.view_logs_btn.pack(fill="x", padx=16, pady=(0, 14))

        tools_row = ctk.CTkFrame(sidebar, fg_color="transparent")
        tools_row.pack(fill="x", padx=16, pady=(0, 16))
        tools_row.grid_columnconfigure(0, weight=1)
        tools_row.grid_columnconfigure(1, weight=1)

        self.settings_btn = ctk.CTkButton(
            tools_row,
            text="Settings",
            image=self.icons.get("settings", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._on_settings_clicked,
            height=36,
            corner_radius=10,
            fg_color="#6B7280",
            hover_color="#4B5563",
            font=("Segoe UI", 11),
        )
        self.settings_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.exit_btn = ctk.CTkButton(
            tools_row,
            text="Exit",
            image=self.icons.get("log-out", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self.window.quit,
            height=36,
            corner_radius=10,
            fg_color=self.COLORS["danger"],
            hover_color=self.COLORS["danger_hover"],
            font=("Segoe UI", 11),
        )
        self.exit_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _build_main_content(self, parent: ctk.CTkFrame) -> None:
        """Create right content panel with status and logs."""
        content = ctk.CTkFrame(
            parent,
            fg_color=self.COLORS["surface"],
            corner_radius=16,
            border_width=1,
            border_color="#D9E0E7",
        )
        content.grid(row=0, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(content, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Activity Dashboard",
            font=("Segoe UI", 20, "bold"),
            text_color=self.COLORS["text"],
        ).grid(row=0, column=0, sticky="w")

        self.status_label = ctk.CTkLabel(
            header,
            text="Inactive",
            font=("Segoe UI", 11, "bold"),
            text_color="#854D0E",
            fg_color="#FEF3C7",
            corner_radius=999,
            padx=14,
            pady=6,
        )
        self.status_label.grid(row=0, column=1, sticky="e")

        log_card = ctk.CTkFrame(
            content,
            fg_color=self.COLORS["surface_alt"],
            corner_radius=12,
        )
        log_card.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        log_card.grid_columnconfigure(0, weight=1)
        log_card.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            log_card,
            text="Activity Log",
            font=("Segoe UI", 13, "bold"),
            text_color=self.COLORS["text"],
        ).grid(row=0, column=0, sticky="w", padx=10, pady=(8, 6))

        self.activity_log = ActivityLogList(log_card, height=260)
        self.activity_log.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

    def _on_select_folder_clicked(self) -> None:
        """Handle the Select Folder button click."""
        if self.on_select_folder:
            self.on_select_folder()

    def _on_monitor_toggled(self) -> None:
        """Handle the Monitor toggle button click."""
        if self.monitoring_active:
            if self.on_stop_monitoring:
                self.on_stop_monitoring()
        else:
            if self.on_start_monitoring:
                self.on_start_monitoring()
    
    def _on_run_now_clicked(self) -> None:
        """Handle the Run Now button click."""
        if self.on_run_now:
            self.on_run_now()
    
    def _on_settings_clicked(self) -> None:
        """Handle the Settings button click."""
        if self.on_settings:
            self.on_settings()
    
    def _on_undo_clicked(self) -> None:
        """Handle the Undo button click."""
        if self.on_undo:
            self.on_undo()

    def _on_view_logs_clicked(self) -> None:
        """Handle the View History button click."""
        if self.on_view_logs:
            self.on_view_logs()

    def set_folder_path(self, folder_path: str) -> None:
        """Update folder display label."""
        path_display = folder_path if len(folder_path) < 58 else f"...{folder_path[-55:]}"
        self.folder_label.configure(text=path_display, text_color=self.COLORS["text"])

    def set_monitoring_status(self, active: bool) -> None:
        """Update the monitoring status in the UI."""
        self.monitoring_active = active
        if active:
            self.status_label.configure(
                text="Monitoring Active",
                text_color="#065F46",
                fg_color="#D1FAE5",
            )
            self.monitor_btn.configure(
                text="Stop Monitoring",
                image=self.stop_monitor_icon,
                fg_color=self.COLORS["danger"],
                hover_color=self.COLORS["danger_hover"],
            )
        else:
            self.status_label.configure(
                text="Inactive",
                text_color="#854D0E",
                fg_color="#FEF3C7",
            )
            self.monitor_btn.configure(
                text="Start Monitoring",
                image=self.start_monitor_icon,
                fg_color=self.COLORS["success"],
                hover_color=self.COLORS["success_hover"],
            )

    def add_log_entry(self, message: object):
        """Add entry to activity log."""
        self.activity_log.append_entry(message)

    def dispatch_to_ui(self, callback: Callable[[], None]) -> None:
        """Dispatch callback on UI event loop for thread safety."""
        self.window.after(0, callback)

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
        """Register controller callbacks for all UI actions."""
        self.on_select_folder = on_select_folder
        self.on_start_monitoring = on_start_monitoring
        self.on_stop_monitoring = on_stop_monitoring
        self.on_run_now = on_run_now
        self.on_settings = on_settings
        self.on_undo = on_undo
        self.on_view_logs = on_view_logs

    def enable_undo_button(self, enable: bool = True):
        """Enable/disable undo button."""
        state = "normal" if enable else "disabled"
        self.undo_btn.configure(state=state)

    def prompt_undo_confirmation(self, action_description: str, on_confirm: Callable[[], None]) -> None:
        """Show undo confirmation dialog with action description and confirm callback."""
        UndoConfirmDialog(self.window, action_description, on_confirm)

    def show_log_viewer(self, log_entries: Sequence[object]) -> None:
        """Show log viewer dialog with a list of log entries."""
        LogViewerDialog(self.window, log_entries)

    def run(self) -> None:
        """Start the main event loop."""
        self.window.mainloop()

if __name__ == "__main__":
    app = MainWindow()
    app.run()