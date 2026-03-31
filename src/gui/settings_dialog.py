"""
Settings Dialog - Configuration UI for SmartSort.
"""

import customtkinter as ctk
from typing import Dict, Callable, Any, List, Optional
from tkinter import messagebox
import logging

try:
    from src.utils.validators import Validators
except ModuleNotFoundError:
    from utils.validators import Validators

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
        self.edit_rule_index: Optional[int] = None
        self.custom_rules: List[Dict[str, str]] = []
        
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Settings")
        self.dialog.geometry("760x620")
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

        self.filename_var = ctk.StringVar(value="")
        self.extension_var = ctk.StringVar(value="")
        self.target_directory_var = ctk.StringVar(value="")

        valid, _, normalized_rules = Validators.validate_custom_rules(self.config.get("custom_rules", []))
        if valid:
            self.custom_rules = normalized_rules
        else:
            self.custom_rules = []
        
        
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
            text="Settings",
            font=("Segoe UI", 20, "bold"),
            text_color=self.COLORS["text"],
        ).pack(anchor="w", padx=16, pady=(16, 4))

        ctk.CTkLabel(
            main_frame,
            text="Configure general behavior and custom sorting rules.",
            font=("Segoe UI", 12),
            text_color=self.COLORS["muted"],
        ).pack(anchor="w", padx=16, pady=(0, 14))

        self.tabview = ctk.CTkTabview(main_frame, fg_color=self.COLORS["surface_alt"])
        self.tabview.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.general_tab = self.tabview.add("General")
        self.rules_tab = self.tabview.add("Sorting Rules")

        self._build_general_tab()
        self._build_sorting_rules_tab()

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

    def _build_general_tab(self) -> None:
        """Build existing general settings controls."""
        form_frame = ctk.CTkFrame(
            self.general_tab,
            fg_color=self.COLORS["surface_alt"],
            corner_radius=12,
        )
        form_frame.pack(fill="x", padx=12, pady=12)

        auto_start_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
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
            form_frame,
            text="Starts monitoring automatically when SmartSort launches.",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
            justify="left",
        ).pack(fill="x", padx=12, pady=(0, 10))

        monitor_interval_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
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
            form_frame,
            text="Allowed range: 1 to 3600.",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 12))

    def _build_sorting_rules_tab(self) -> None:
        """Build custom sorting rules management UI."""
        ctk.CTkLabel(
            self.rules_tab,
            text="Custom rules are checked before default category rules.",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
            justify="left",
        ).pack(fill="x", padx=12, pady=(12, 8))

        input_frame = ctk.CTkFrame(self.rules_tab, fg_color=self.COLORS["surface_alt"], corner_radius=12)
        input_frame.pack(fill="x", padx=12, pady=(0, 8))

        name_ext_row = ctk.CTkFrame(input_frame, fg_color="transparent")
        name_ext_row.pack(fill="x", padx=12, pady=(12, 8))
        name_ext_row.grid_columnconfigure(0, weight=1)
        name_ext_row.grid_columnconfigure(1, weight=1)

        self.filename_entry = ctk.CTkEntry(
            name_ext_row,
            textvariable=self.filename_var,
            placeholder_text="Filename contains (case-sensitive)",
            height=34,
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 12),
        )
        self.filename_entry.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.extension_entry = ctk.CTkEntry(
            name_ext_row,
            textvariable=self.extension_var,
            placeholder_text="Extension (e.g. cdr or .cdr)",
            height=34,
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 12),
        )
        self.extension_entry.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        target_row = ctk.CTkFrame(input_frame, fg_color="transparent")
        target_row.pack(fill="x", padx=12, pady=(0, 8))

        self.target_entry = ctk.CTkEntry(
            target_row,
            textvariable=self.target_directory_var,
            placeholder_text="Sorting directory name (e.g. CV Files)",
            height=34,
            corner_radius=8,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 12),
        )
        self.target_entry.pack(side="left", fill="x", expand=True)

        self.add_or_update_btn = ctk.CTkButton(
            target_row,
            text="Add Rule",
            command=self._add_or_update_rule,
            width=120,
            height=34,
            corner_radius=8,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
            font=("Segoe UI", 12, "bold"),
        )
        self.add_or_update_btn.pack(side="right", padx=(8, 0))

        self.rule_status_label = ctk.CTkLabel(
            input_frame,
            text="",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
            justify="left",
        )
        self.rule_status_label.pack(fill="x", padx=12, pady=(0, 10))

        list_wrapper = ctk.CTkFrame(self.rules_tab, fg_color=self.COLORS["surface_alt"], corner_radius=12)
        list_wrapper.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        ctk.CTkLabel(
            list_wrapper,
            text="Rules (highest priority shown first)",
            font=("Segoe UI", 12, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 6))

        self.rule_list_frame = ctk.CTkScrollableFrame(list_wrapper, fg_color=self.COLORS["surface"])
        self.rule_list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self._refresh_rules_list()

    def _add_or_update_rule(self) -> None:
        """Add a new rule or update the selected rule."""
        candidate_rule = {
            "filename_contains": self.filename_var.get().strip(),
            "extension": self.extension_var.get().strip(),
            "target_directory": self.target_directory_var.get().strip(),
        }

        valid, message, normalized_rule = Validators.validate_custom_rule_entry(candidate_rule)
        if not valid:
            self._set_rule_status(message, is_error=True)
            return

        duplicate_key = (
            normalized_rule["filename_contains"],
            normalized_rule["extension"],
            normalized_rule["target_directory"].lower(),
        )

        for index, existing in enumerate(self.custom_rules):
            if self.edit_rule_index is not None and index == self.edit_rule_index:
                continue
            existing_key = (
                existing["filename_contains"],
                existing["extension"],
                existing["target_directory"].lower(),
            )
            if existing_key == duplicate_key:
                self._set_rule_status("Duplicate rule is not allowed.", is_error=True)
                return

        if self.edit_rule_index is None:
            self.custom_rules.append(normalized_rule)
            self._set_rule_status("Rule added.", is_error=False)
        else:
            self.custom_rules[self.edit_rule_index] = normalized_rule
            self._set_rule_status("Rule updated.", is_error=False)

        self._clear_rule_editor()
        self._refresh_rules_list()

    def _clear_rule_editor(self) -> None:
        """Reset rule editor inputs and mode."""
        self.filename_var.set("")
        self.extension_var.set("")
        self.target_directory_var.set("")
        self.edit_rule_index = None
        self.add_or_update_btn.configure(text="Add Rule")

    def _set_rule_status(self, message: str, is_error: bool) -> None:
        """Show feedback under the rule editor fields."""
        status_color = self.COLORS["danger"] if is_error else self.COLORS["muted"]
        self.rule_status_label.configure(text=message, text_color=status_color)

    def _priority_value(self, rule: Dict[str, str]) -> int:
        """Return display priority value for one custom rule."""
        has_name = bool(rule.get("filename_contains", ""))
        has_ext = bool(rule.get("extension", ""))
        if has_name and has_ext:
            return 3
        if has_name:
            return 2
        return 1

    def _rule_description(self, rule: Dict[str, str]) -> str:
        """Build a readable rule summary."""
        filename_contains = rule.get("filename_contains", "")
        extension = rule.get("extension", "")
        target_directory = rule.get("target_directory", "")

        if filename_contains and extension:
            condition = f'Name contains "{filename_contains}" and extension is .{extension}'
        elif filename_contains:
            condition = f'Name contains "{filename_contains}"'
        else:
            condition = f'Extension is .{extension}'

        return f"{condition} -> {target_directory}"

    def _refresh_rules_list(self) -> None:
        """Re-render rule list sorted by priority and stable insertion order."""
        for child in self.rule_list_frame.winfo_children():
            child.destroy()

        if not self.custom_rules:
            ctk.CTkLabel(
                self.rule_list_frame,
                text="No custom rules yet.",
                font=("Segoe UI", 12),
                text_color=self.COLORS["muted"],
                anchor="w",
            ).pack(fill="x", padx=8, pady=8)
            return

        sorted_indices = sorted(
            range(len(self.custom_rules)),
            key=lambda index: (-self._priority_value(self.custom_rules[index]), index),
        )

        for display_position, rule_index in enumerate(sorted_indices, start=1):
            rule = self.custom_rules[rule_index]
            row = ctk.CTkFrame(self.rule_list_frame, fg_color=self.COLORS["surface_alt"], corner_radius=8)
            row.pack(fill="x", padx=6, pady=4)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"{display_position}. {self._rule_description(rule)}",
                font=("Segoe UI", 11),
                text_color=self.COLORS["text"],
                anchor="w",
                justify="left",
            ).grid(row=0, column=0, sticky="w", padx=10, pady=8)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=1, sticky="e", padx=8, pady=6)

            edit_btn = ctk.CTkButton(
                actions,
                text="Edit",
                width=60,
                height=28,
                corner_radius=8,
                fg_color=self.COLORS["primary"],
                hover_color=self.COLORS["primary_hover"],
                command=lambda idx=rule_index: self._start_edit_rule(idx),
            )
            edit_btn.pack(side="left", padx=(0, 6))

            delete_btn = ctk.CTkButton(
                actions,
                text="Delete",
                width=64,
                height=28,
                corner_radius=8,
                fg_color=self.COLORS["danger"],
                hover_color=self.COLORS["danger_hover"],
                command=lambda idx=rule_index: self._delete_rule(idx),
            )
            delete_btn.pack(side="left")

    def _start_edit_rule(self, rule_index: int) -> None:
        """Load selected rule into the editor."""
        rule = self.custom_rules[rule_index]
        self.filename_var.set(rule.get("filename_contains", ""))
        self.extension_var.set(rule.get("extension", ""))
        self.target_directory_var.set(rule.get("target_directory", ""))
        self.edit_rule_index = rule_index
        self.add_or_update_btn.configure(text="Update Rule")
        self._set_rule_status("Editing selected rule.", is_error=False)
        self.filename_entry.focus_set()

    def _delete_rule(self, rule_index: int) -> None:
        """Delete one custom rule from the editor list."""
        self.custom_rules.pop(rule_index)

        if self.edit_rule_index == rule_index:
            self._clear_rule_editor()
        elif self.edit_rule_index is not None and self.edit_rule_index > rule_index:
            self.edit_rule_index -= 1

        self._set_rule_status("Rule deleted.", is_error=False)
        self._refresh_rules_list()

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

            valid_rules, rule_error, normalized_rules = Validators.validate_custom_rules(self.custom_rules)
            if not valid_rules:
                messagebox.showerror("Invalid Rules", rule_error, parent=self.dialog)
                return

            self.config["application"]["auto_start"] = auto_start_value
            self.config["monitoring"]["monitor_interval_seconds"] = interval_value
            self.config["custom_rules"] = normalized_rules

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