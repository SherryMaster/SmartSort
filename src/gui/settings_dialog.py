"""
Settings Dialog - Configuration UI for SmartSort.
"""

import customtkinter as ctk
from typing import Dict, Callable, Any
from tkinter import messagebox
import logging

logger = logging.getLogger(__name__)

class SettingsDialog:
    """Settings dialog for configuring SmartSort."""

    COLORS = {
        "bg": "#F4F6F8",
        "surface": "#FFFFFF",
        "surface_alt": "#EDF2F7",
        "primary": "#0F6CBD",
        "primary_hover": "#0C568F",
        "danger": "#C0392B",
        "danger_hover": "#992D22",
        "text": "#1F2A37",
        "muted": "#5F6B7A",
    }
    
    def __init__(self, parent, current_config: Dict[str, Any], on_save: Callable[[Dict[str, Any]], None]) -> None:
        """Initialize the settings dialog with parent window, config, and save callback."""
        
        self.parent = parent
        self.config = current_config.copy()
        self.on_save = on_save
        
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Settings")
        self.dialog.geometry("560x430")
        self.dialog.resizable(False, False)
        self.dialog.configure(fg_color=self.COLORS["bg"])
        
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.focus_force()
        
        app_config = self.config.get("application", {})
        self.auto_start_var = ctk.BooleanVar(value=app_config.get("auto_start", False))
        
        monitor_config = self.config.get("monitoring", {})
        interval_value = str(monitor_config.get("monitor_interval_seconds", 5))
        self.interval_var = ctk.StringVar(value=interval_value) 
        
        
        self._build_ui()
        self.dialog.after(10, self.monitor_interval_entry.focus_set)
    
    def _build_ui(self):
        """Build the user interface for the settings dialog."""
        main_frame = ctk.CTkFrame(
            self.dialog,
            fg_color=self.COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color="#D9E0E7",
        )
        main_frame.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(
            main_frame,
            text="General Settings",
            font=("Segoe UI", 20, "bold"),
            text_color=self.COLORS["text"],
        ).pack(anchor="w", padx=16, pady=(16, 4))

        ctk.CTkLabel(
            main_frame,
            text="Control startup behavior and monitoring frequency.",
            font=("Segoe UI", 12),
            text_color=self.COLORS["muted"],
        ).pack(anchor="w", padx=16, pady=(0, 14))

        self.form_frame = ctk.CTkFrame(
            main_frame,
            fg_color=self.COLORS["surface_alt"],
            corner_radius=12,
        )
        self.form_frame.pack(fill="x", padx=16, pady=(0, 16))

        auto_start_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        auto_start_frame.pack(fill="x", padx=12, pady=(12, 8))

        ctk.CTkLabel(
            auto_start_frame,
            text="Auto-start monitoring",
            font=("Segoe UI", 12, "bold"),
            text_color=self.COLORS["text"],
        ).pack(side="left", pady=4)

        auto_start_checkbox = ctk.CTkCheckBox(
            auto_start_frame,
            text="",
            variable=self.auto_start_var,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
        )
        auto_start_checkbox.pack(side="right", pady=4)

        ctk.CTkLabel(
            self.form_frame,
            text="Starts monitoring automatically when SmartSort launches.",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
            justify="left",
        ).pack(fill="x", padx=12, pady=(0, 10))

        monitor_interval_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        monitor_interval_frame.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(
            monitor_interval_frame,
            text="Monitoring interval (seconds)",
            font=("Segoe UI", 12, "bold"),
            text_color=self.COLORS["text"],
        ).pack(side="left", pady=4)

        self.monitor_interval_entry = ctk.CTkEntry(
            monitor_interval_frame,
            textvariable=self.interval_var,
            placeholder_text="e.g. 5",
            width=120,
            height=34,
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 12),
        )
        self.monitor_interval_entry.pack(side="right", pady=4)

        ctk.CTkLabel(
            self.form_frame,
            text="Allowed range: 1 to 3600.",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 12))

        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=16, pady=(0, 16))
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Changes",
            command=self._save,
            height=38,
            corner_radius=10,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
            font=("Segoe UI", 12, "bold"),
        )
        save_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self._cancel,
            height=38,
            corner_radius=10,
            fg_color=self.COLORS["danger"],
            hover_color=self.COLORS["danger_hover"],
            font=("Segoe UI", 12),
        )
        cancel_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _save(self):
        """Handle saving the settings."""
        try:
            if "application" not in self.config:
                self.config["application"] = {}
            
            if "monitoring" not in self.config:
                self.config["monitoring"] = {}
            
            auto_start_value = self.auto_start_var.get()
            interval_value_text = self.interval_var.get().strip()
            
            try:
                interval_value = int(interval_value_text)
            except ValueError:
                messagebox.showerror("Invalid Input", "Monitoring interval must be a whole number.", parent=self.dialog)
                return

            if interval_value <= 0:
                messagebox.showerror("Invalid Input", "Monitoring interval must be greater than 0.", parent=self.dialog)
                return

            if interval_value > 3600:
                messagebox.showerror("Invalid Input", "Monitoring interval must be 3600 seconds or less.", parent=self.dialog)
                return

            self.config["application"]["auto_start"] = auto_start_value
            self.config["monitoring"]["monitor_interval_seconds"] = interval_value

            if self.on_save:
                self.on_save(self.config)
            
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while saving settings: {str(e)}", parent=self.dialog)
            logger.error("Error occurred while saving settings: %s", str(e))
        
    def _cancel(self):
        """Handle canceling the settings dialog."""
        self.dialog.destroy()

if __name__ == "__main__":
    # Example usage
    def save_settings(config):
        print("Settings saved:", config)
    
    root = ctk.CTk()
    # root.withdraw()  # Hide the main window
    current_config = {
        "application": {
            "auto_start": False
        },
        "monitoring": {
            "monitor_interval_seconds": 5
        }
    }
    SettingsDialog(root, current_config, save_settings)
    root.mainloop()