"""
Main Application Window - CustomTkinter based GUI.
"""

import customtkinter as ctk
import logging
from typing import Callable

logger = logging.getLogger(__name__)

class MainWindow:
    """Main application window for SmartSort."""
    
    def __init__(self, width: int = 900, height: int = 600) -> None:
        """Initialize the main window."""
        self.window = ctk.CTk()
        self.window.title("SmartSort - File Organization Utility")
        self.window.geometry(f"{width}x{height}")
        self.window.minsize(800, 500)
        
        self.on_select_folder: Callable | None = None
        self.on_start_monitoring: Callable | None = None
        self.on_stop_monitoring: Callable | None = None
        self.on_run_now: Callable | None = None
        self.on_settings: Callable | None = None
        self.on_undo: Callable | None = None
        
        self.monitoring_active = False
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the user interface."""
        # Header frame
        header_frame = ctk.CTkFrame(self.window)
        header_frame.pack(side="top", fill="x", padx=10, pady=10)

        title_label = ctk.CTkLabel(
            header_frame,
            text="SmartSort - File Organization Utility",
            font=("Arial", 18, "bold")
        )
        title_label.pack(side="left")

        self.status_label = ctk.CTkLabel(
            header_frame,
            text="Status: Inactive",
            text_color="orange",
            font=("Arial", 10)
        )
        self.status_label.pack(side="right")

        # Separator
        ctk.CTkLabel(self.window, text="").pack()

        # Main content frame
        content_frame = ctk.CTkFrame(self.window)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Left panel - Controls
        left_panel = ctk.CTkFrame(content_frame)
        left_panel.pack(side="left", fill="y", padx=(0, 10))

        # Folder selection
        ctk.CTkLabel(left_panel, text="Directory", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        self.folder_label = ctk.CTkLabel(
            left_panel,
            text="No folder selected",
            text_color="gray",
            wraplength=200,
        )
        self.folder_label.pack(pady=(0, 10))

        self.select_btn = ctk.CTkButton(
            left_panel,
            text="Select Folder",
            command=self._on_select_folder_clicked
        )
        self.select_btn.pack(fill="x", pady=(0, 15))

        # Monitoring controls
        ctk.CTkLabel(left_panel, text="Monitoring", font=("Arial", 12, "bold")).pack(pady=(0, 5))

        self.monitor_btn = ctk.CTkButton(
            left_panel,
            text="Start Monitoring",
            command=self._on_monitor_toggled
        )
        self.monitor_btn.pack(fill="x", pady=(0, 10))

        # Run now button
        self.run_now_btn = ctk.CTkButton(
            left_panel,
            text="Run Now (Manual)",
            fg_color="green",
            command=self._on_run_now_clicked
        )
        self.run_now_btn.pack(fill="x", pady=(0, 15))

        # Undo button
        self.undo_btn = ctk.CTkButton(
            left_panel,
            text="Undo Last Action",
            fg_color="orange",
            command=self._on_undo_clicked,
            state="disabled"
        )
        self.undo_btn.pack(fill="x", pady=(0, 15))

        # Settings button
        self.settings_btn = ctk.CTkButton(
            left_panel,
            text="Settings",
            fg_color="gray",
            command=self._on_settings_clicked
        )
        self.settings_btn.pack(fill="x", pady=(0, 20))

        # Exit button
        self.exit_btn = ctk.CTkButton(
            left_panel,
            text="Exit",
            fg_color="red",
            command=self.window.quit
        )
        self.exit_btn.pack(fill="x")

        # Right panel - Logs
        right_panel = ctk.CTkFrame(content_frame)
        right_panel.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(right_panel, text="Activity Log", font=("Arial", 12, "bold")).pack(pady=(0, 5))

        self.log_textbox = ctk.CTkTextbox(
            right_panel,
            height=400,
            corner_radius=5,
            state="disabled"
        )
        self.log_textbox.pack(fill="both", expand=True)
    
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
    
    def set_folder_path(self, folder_path: str) -> None:
        """Update folder display label."""
        path_display = folder_path if len(folder_path) < 40 else f"...{folder_path[-37:]}"
        self.folder_label.configure(text=path_display, text_color="white")
    
    def set_monitoring_status(self, active: bool) -> None:
        """Update the monitoring status in the UI."""
        self.monitoring_active = active
        if active:
            self.status_label.configure(text="Status: Monitoring Active", text_color="green")
            self.monitor_btn.configure(text="Stop Monitoring", fg_color="#d32f2f")
        else:
            self.status_label.configure(text="Status: Inactive", text_color="orange")
            self.monitor_btn.configure(text="Start Monitoring", fg_color="#1f6f2e")
    
    def add_log_entry(self, message: str):
        """Add entry to activity log."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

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
    ) -> None:
        """Register controller callbacks for all UI actions."""
        self.on_select_folder = on_select_folder
        self.on_start_monitoring = on_start_monitoring
        self.on_stop_monitoring = on_stop_monitoring
        self.on_run_now = on_run_now
        self.on_settings = on_settings
        self.on_undo = on_undo
    
    def enable_undo_button(self, enable: bool = True):
        """Enable/disable undo button."""
        state = "normal" if enable else "disabled"
        self.undo_btn.configure(state=state)
    
    def run(self) -> None:
        """Start the main event loop."""
        self.window.mainloop()

if __name__ == "__main__":
    app = MainWindow()
    app.run()