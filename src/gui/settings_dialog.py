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
    
    def __init__(self, parent, current_config: Dict[str, Any], on_save: Callable[[Dict[str, Any]], None]) -> None:
        """Initialize the settings dialog with parent window, config, and save callback."""
        
        self.parent = parent
        self.config = current_config.copy()
        self.on_save = on_save
        
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("SmartSort Settings")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.focus_force()
        
        app_config = self.config.get("application", {})
        self.auto_start_var = ctk.BooleanVar(value=app_config.get("auto_start", False))
        
        monitor_config = self.config.get("monitoring", {})
        interval_value = str(monitor_config.get("monitor_interval_seconds", 5))
        self.interval_var = ctk.StringVar(value=interval_value) 
        
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the user interface for the settings dialog."""
        # Create main content frame with padding
        main_frame = ctk.CTkFrame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        # Add title label
        title_label = ctk.CTkLabel(
            main_frame,
            text="General Settings",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(0, 15))

        self.form_frame = ctk.CTkFrame(main_frame)
        self.form_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        auto_start_frame = ctk.CTkFrame(self.form_frame)
        auto_start_frame.pack(fill="x", pady=10)
        
        auto_start_label = ctk.CTkLabel(
            auto_start_frame,
            text="Auto start monitoring on startup:",
            font=("Arial", 12)
        )
        auto_start_label.pack(side="left", padx=10, pady=4)

        auto_start_checkbox = ctk.CTkCheckBox(
            auto_start_frame,
            text="",
            variable=self.auto_start_var
        )
        auto_start_checkbox.pack(side="right", padx=10, pady=4)
        
        
        monitor_interval_frame = ctk.CTkFrame(self.form_frame)
        monitor_interval_frame.pack(fill="x", pady=(0, 10))
        
        monitor_interval_label = ctk.CTkLabel(
            monitor_interval_frame,
            text="Monitoring Interval (seconds):",
            font=("Arial", 12)
        )
        monitor_interval_label.pack(side="left", padx=10, pady=4)

        monitor_interval_entry = ctk.CTkEntry(
            monitor_interval_frame,
            textvariable=self.interval_var,
            placeholder_text="Enter interval in seconds",
            width=100
        )
        monitor_interval_entry.pack(side="right", padx=10, pady=4)


        # Create button frame at bottom
        button_frame = ctk.CTkFrame(self.dialog)
        button_frame.pack(fill="x", padx=15, pady=15)

        # Save button
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save",
            command=self._save,
            fg_color="#1f6f2e",
            hover_color="#2d8c3e"
        )
        save_btn.pack(side="left", padx=(0, 10))

        # Cancel button
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self._cancel,
            fg_color="gray",
            hover_color="dimgray"
        )
        cancel_btn.pack(side="left")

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
                messagebox.showerror("Invalid Input", "Monitoring interval must be a whole number.")
                return

            if interval_value <= 0:
                messagebox.showerror("Invalid Input", "Monitoring interval must be greater than 0.")
                return

            if interval_value > 3600:
                messagebox.showerror("Invalid Input", "Monitoring interval must be 3600 seconds or less.")
                return

            self.config["application"]["auto_start"] = auto_start_value
            self.config["monitoring"]["monitor_interval_seconds"] = interval_value

            if self.on_save:
                self.on_save(self.config)
            
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while saving settings: {str(e)}")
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