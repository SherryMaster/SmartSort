"""
Settings Dialog - Configuration UI for SmartSort.
"""

import os
import subprocess
import sys
import customtkinter as ctk
from copy import deepcopy
from typing import Dict, Callable, Any, List, Optional
from tkinter import messagebox
import logging

try:
    from src.utils.validators import Validators
except ModuleNotFoundError:
    from utils.validators import Validators

try:
    from src.utils.config_manager import get_default_config_template
except ModuleNotFoundError:
    from utils.config_manager import get_default_config_template

try:
    from src.utils.constants import log_directory
except ModuleNotFoundError:
    from utils.constants import log_directory

try:
    from src.gui.theme import COLORS, ICON_SIZE_BUTTON, ICON_SIZE_COMPACT, IconManager
except ModuleNotFoundError:
    from gui.theme import COLORS, ICON_SIZE_BUTTON, ICON_SIZE_COMPACT, IconManager

logger = logging.getLogger(__name__)

class SettingsDialog:
    """Settings dialog for configuring SmartSort."""

    COLORS = COLORS
    
    def __init__(self, parent, current_config: Dict[str, Any], on_save: Callable[[Dict[str, Any]], None]) -> None:
        """Initialize the settings dialog with parent window, config, and save callback."""
        
        self.parent = parent
        self.config = deepcopy(current_config)
        self.on_save = on_save
        self.edit_rule_index: Optional[int] = None
        self.custom_rules: List[Dict[str, str]] = []
        self.icons = IconManager()

        self.add_rule_icon = self.icons.get("plus", size=ICON_SIZE_COMPACT)
        self.update_rule_icon = self.icons.get("save", size=ICON_SIZE_COMPACT)
        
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

        self.filename_var = ctk.StringVar(value="")
        self.extension_var = ctk.StringVar(value="")
        self.target_directory_var = ctk.StringVar(value="")

        valid, _, normalized_rules = Validators.validate_custom_rules(self.config.get("custom_rules", []))
        if valid:
            self.custom_rules = normalized_rules
        else:
            self.custom_rules = []
        
        
        self._build_ui()
    
    def _build_ui(self):
        """Build the user interface for the settings dialog."""
        self.dialog.grid_columnconfigure(0, weight=1)
        self.dialog.grid_rowconfigure(0, weight=1)

        main_frame = ctk.CTkFrame(
            self.dialog,
            fg_color=self.COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color="#D9E0E7",
        )
        main_frame.grid(row=0, column=0, sticky="nsew", padx=18, pady=18)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=0)

        self.tabview = ctk.CTkTabview(main_frame, fg_color=self.COLORS["surface_alt"], height=470)
        self.tabview.grid(row=0, column=0, sticky="nsew", padx=12, pady=(10, 10))


        self.general_tab = self.tabview.add("General")
        self.rules_tab = self.tabview.add("Sorting Rules")

        self._build_general_tab()
        self._build_sorting_rules_tab()

        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 16))
        button_frame.grid_columnconfigure(0, weight=0)
        button_frame.grid_columnconfigure(1, weight=1)
        button_frame.grid_columnconfigure(2, weight=1)

        reset_btn = ctk.CTkButton(
            button_frame,
            text="Reset To Defaults",
            image=self.icons.get("refresh-cw", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._reset_to_defaults,
            height=38,
            corner_radius=10,
            fg_color="#B45309",
            hover_color="#92400E",
            font=("Segoe UI", 11, "bold"),
        )
        reset_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Changes",
            image=self.icons.get("save", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._save,
            height=38,
            corner_radius=10,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
            font=("Segoe UI", 12, "bold"),
        )
        save_btn.grid(row=0, column=1, sticky="ew", padx=(0, 6))

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            image=self.icons.get("x", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._cancel,
            height=38,
            corner_radius=10,
            fg_color=self.COLORS["danger"],
            hover_color=self.COLORS["danger_hover"],
            font=("Segoe UI", 12),
        )
        cancel_btn.grid(row=0, column=2, sticky="ew", padx=(6, 0))

    def _build_general_tab(self) -> None:
        """Build existing general settings controls."""
        self.general_tab.grid_columnconfigure(0, weight=1)
        self.general_tab.grid_rowconfigure(0, weight=0)
        self.general_tab.grid_rowconfigure(1, weight=0)
        self.general_tab.grid_rowconfigure(2, weight=1)

        form_frame = ctk.CTkFrame(
            self.general_tab,
            fg_color=self.COLORS["surface_alt"],
            corner_radius=8,
        )
        form_frame.grid(row=0, column=0, sticky="new", padx=8, pady=8)
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_rowconfigure(0, weight=0)
        form_frame.grid_rowconfigure(1, weight=0)

        auto_start_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        auto_start_frame.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))
        auto_start_frame.grid_columnconfigure(0, weight=1)
        auto_start_frame.grid_columnconfigure(1, weight=0)
        
        auto_start_info_frame = ctk.CTkFrame(auto_start_frame, fg_color="transparent")
        auto_start_info_frame.grid(row=0, column=0, sticky="w", padx=8, pady=(4, 2))
        auto_start_info_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            auto_start_info_frame,
            text="Auto-start monitoring",
            font=("Segoe UI", 12, "bold"),
            text_color=self.COLORS["text"],
        ).grid(row=0, column=0, sticky="w", pady=(0, 1))

        ctk.CTkLabel(
            auto_start_info_frame,
            text="Starts monitoring automatically when SmartSort launches.",
            font=("Segoe UI", 10),
            text_color=self.COLORS["muted"],
            anchor="w",
            justify="left",
        ).grid(row=1, column=0, sticky="w")
        
        auto_start_checkbox = ctk.CTkCheckBox(
            auto_start_frame,
            text="",
            variable=self.auto_start_var,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
        )
        auto_start_checkbox.grid(row=0, column=1, sticky="e", padx=(0, 8), pady=4)

        logs_frame = ctk.CTkFrame(
            self.general_tab,
            fg_color=self.COLORS["surface_alt"],
            corner_radius=8,
        )
        logs_frame.grid(row=1, column=0, sticky="new", padx=8, pady=(0, 8))
        logs_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            logs_frame,
            text="Logs folder",
            font=("Segoe UI", 12, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 2))

        log_path = str(log_directory())
        ctk.CTkLabel(
            logs_frame,
            text=f"SmartSort saves log files in:\n{log_path}",
            font=("Segoe UI", 10),
            text_color=self.COLORS["muted"],
            anchor="w",
            justify="left",
            wraplength=560,
        ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))

        ctk.CTkButton(
            logs_frame,
            text="Open Logs Folder",
            image=self.icons.get("folder-open", size=ICON_SIZE_BUTTON),
            compound="left",
            command=self._open_logs_folder,
            height=36,
            corner_radius=10,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
            font=("Segoe UI", 11, "bold"),
        ).grid(row=2, column=0, sticky="w", padx=12, pady=(0, 12))

    def _open_logs_folder(self) -> None:
        """Open the folder where SmartSort writes log files."""
        try:
            logs_path = log_directory()
            logs_path.mkdir(parents=True, exist_ok=True)

            if sys.platform.startswith("win"):
                os.startfile(logs_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", str(logs_path)], check=False)
            else:
                subprocess.run(["xdg-open", str(logs_path)], check=False)
        except Exception as exc:
            logger.error("Failed to open logs folder: %s", exc)
            messagebox.showerror(
                "Open Logs Folder",
                f"Unable to open the logs folder:\n{exc}",
                parent=self.dialog,
            )

    def _build_sorting_rules_tab(self) -> None:
        """Build custom sorting rules management UI - ultra compact version."""
        self.rules_tab.grid_columnconfigure(0, weight=1)
        self.rules_tab.grid_rowconfigure(3, weight=1)

        # Form section header
        form_header = ctk.CTkLabel(
            self.rules_tab,
            text="New Rule",
            font=("Segoe UI", 14, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        )
        form_header.grid(row=0, column=0, sticky="w", padx=8, pady=(8, 4))

        # Input form - visually structured rule builder
        input_frame = ctk.CTkFrame(self.rules_tab, fg_color=self.COLORS["surface_alt"], corner_radius=6)
        input_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 3))
        input_frame.grid_columnconfigure(0, weight=1)
        input_frame.grid_rowconfigure(0, weight=0)
        input_frame.grid_rowconfigure(1, weight=0)

        rule_row = ctk.CTkFrame(input_frame, fg_color="transparent")
        rule_row.grid(row=0, column=0, sticky="ew", padx=6, pady=(4, 2))
        rule_row.grid_columnconfigure(0, weight=3)
        rule_row.grid_columnconfigure(1, weight=0)
        rule_row.grid_columnconfigure(2, weight=2)

        # Left side: filename + extension grouped together
        conditions_frame = ctk.CTkFrame(rule_row, fg_color="transparent")
        conditions_frame.grid(row=0, column=0, sticky="ew")
        conditions_frame.grid_columnconfigure(0, weight=1)
        conditions_frame.grid_columnconfigure(1, weight=1)

        filename_field = ctk.CTkFrame(conditions_frame, fg_color="transparent")
        filename_field.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        ctk.CTkLabel(
            filename_field,
            text="Filename Contains",
            font=("Segoe UI", 11, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.filename_entry = ctk.CTkEntry(
            filename_field,
            textvariable=self.filename_var,
            height=28,
            corner_radius=4,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 11),
        )
        self.filename_entry.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        filename_field.grid_columnconfigure(0, weight=1)

        extension_field = ctk.CTkFrame(conditions_frame, fg_color="transparent")
        extension_field.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        ctk.CTkLabel(
            extension_field,
            text="Extension",
            font=("Segoe UI", 11, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.extension_entry = ctk.CTkEntry(
            extension_field,
            textvariable=self.extension_var,
            height=28,
            corner_radius=4,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 11),
        )
        self.extension_entry.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        extension_field.grid_columnconfigure(0, weight=1)

        # Middle arrow to clarify flow
        ctk.CTkLabel(
            rule_row,
            text="→",
            font=("Segoe UI", 26, "bold"),
            text_color=self.COLORS["muted"],
            anchor="center",
        ).grid(row=0, column=1, padx=6, pady=(14, 0))

        # Right side: destination directory
        destination_field = ctk.CTkFrame(rule_row, fg_color="transparent")
        destination_field.grid(row=0, column=2, sticky="ew")

        ctk.CTkLabel(
            destination_field,
            text="Directory",
            font=("Segoe UI", 11, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.target_entry = ctk.CTkEntry(
            destination_field,
            textvariable=self.target_directory_var,
            height=28,
            corner_radius=4,
            border_color="#CBD5E1",
            fg_color="#F8FAFC",
            text_color=self.COLORS["text"],
            font=("Segoe UI", 11),
        )
        self.target_entry.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        destination_field.grid_columnconfigure(0, weight=1)

        # Button row below full rule structure
        action_row = ctk.CTkFrame(input_frame, fg_color="transparent")
        action_row.grid(row=1, column=0, sticky="ew", padx=6, pady=(2, 4))
        action_row.grid_columnconfigure(0, weight=1)
        action_row.grid_columnconfigure(1, weight=0)
        action_row.grid_columnconfigure(2, weight=0)

        self.add_or_update_btn = ctk.CTkButton(
            action_row,
            text="Add",
            image=self.add_rule_icon,
            compound="left",
            command=self._add_or_update_rule,
            width=92,
            height=28,
            corner_radius=4,
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["primary_hover"],
            font=("Segoe UI", 11, "bold"),
        )
        self.add_or_update_btn.grid(row=0, column=1, sticky="e", padx=(6, 2))

        self.cancel_edit_btn = ctk.CTkButton(
            action_row,
            text="Cancel",
            image=self.icons.get("x", size=ICON_SIZE_COMPACT),
            compound="left",
            command=self._cancel_edit_mode,
            width=88,
            height=28,
            corner_radius=4,
            fg_color=self.COLORS["danger"],
            hover_color=self.COLORS["danger_hover"],
            font=("Segoe UI", 11, "bold"),
        )
        self.cancel_edit_btn.grid(row=0, column=2, sticky="e")
        self.cancel_edit_btn.grid_remove()  # Hidden by default

        # Status label (compact, single line)
        self.rule_status_label = ctk.CTkLabel(
            action_row,
            text="",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
        )
        self.rule_status_label.grid(row=0, column=0, sticky="w")

        # Rules list section - takes up remaining space
        list_header_frame = ctk.CTkFrame(self.rules_tab, fg_color="transparent")
        list_header_frame.grid(row=2, column=0, sticky="ew", padx=8, pady=(0, 2))
        list_header_frame.grid_columnconfigure(0, weight=0)
        list_header_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            list_header_frame,
            text="Your Rules",
            font=("Segoe UI", 14, "bold"),
            text_color=self.COLORS["text"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.rules_count_label = ctk.CTkLabel(
            list_header_frame,
            text="",
            font=("Segoe UI", 11),
            text_color=self.COLORS["muted"],
            anchor="w",
        )
        self.rules_count_label.grid(row=0, column=1, sticky="w", padx=(6, 0))

        list_wrapper = ctk.CTkFrame(self.rules_tab, fg_color=self.COLORS["surface_alt"], corner_radius=6)
        list_wrapper.grid(row=3, column=0, sticky="nsew", padx=8, pady=(0, 4))
        list_wrapper.grid_columnconfigure(0, weight=1)
        list_wrapper.grid_rowconfigure(0, weight=1)

        self.rule_list_frame = ctk.CTkScrollableFrame(list_wrapper, fg_color=self.COLORS["surface"])
        self.rule_list_frame.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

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
                self._set_rule_status("This rule already exists.", is_error=True)
                return

        if self.edit_rule_index is None:
            self.custom_rules.append(normalized_rule)
            success_msg = "Rule added successfully"
        else:
            self.custom_rules[self.edit_rule_index] = normalized_rule
            success_msg = "Rule updated successfully"

        self._set_rule_status(success_msg, is_error=False)
        self._clear_rule_editor()
        self._refresh_rules_list()
        
        # Auto-dismiss success message after 3 seconds
        self.dialog.after(3000, lambda: self._set_rule_status("", is_error=False) if self.edit_rule_index is None else None)

    def _clear_rule_editor(self) -> None:
        """Reset rule editor inputs and mode."""
        self.filename_var.set("")
        self.extension_var.set("")
        self.target_directory_var.set("")
        self.edit_rule_index = None
        self.add_or_update_btn.configure(text="Add", image=self.add_rule_icon)
        self.cancel_edit_btn.grid_remove()  # Hide cancel button
        self._set_rule_status("", is_error=False)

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
        """Build a readable rule summary with improved formatting."""
        filename_contains = rule.get("filename_contains", "")
        extension = rule.get("extension", "")
        target_directory = rule.get("target_directory", "")

        conditions = []
        if filename_contains:
            conditions.append(f"filename contains '{filename_contains}'")
        if extension:
            conditions.append(f"extension is .{extension}")

        condition_text = " & ".join(conditions) if conditions else ""
        return f"Matches: {condition_text} → {target_directory}"

    def _refresh_rules_list(self) -> None:
        """Re-render rule list sorted by priority and stable insertion order."""
        for child in self.rule_list_frame.winfo_children():
            child.destroy()

        self.rule_list_frame.grid_columnconfigure(0, weight=1)

        # Update rule count label
        rule_count = len(self.custom_rules)
        if rule_count == 0:
            self.rules_count_label.configure(text="")
        elif rule_count == 1:
            self.rules_count_label.configure(text="1 rule")
        else:
            self.rules_count_label.configure(text=f"{rule_count} rules")

        if not self.custom_rules:
            ctk.CTkLabel(
                self.rule_list_frame,
                text="No rules yet",
                font=("Segoe UI", 12),
                text_color=self.COLORS["muted"],
                anchor="w",
            ).grid(row=0, column=0, sticky="ew", padx=4, pady=6)
            return

        sorted_indices = sorted(
            range(len(self.custom_rules)),
            key=lambda index: (-self._priority_value(self.custom_rules[index]), index),
        )

        for display_position, rule_index in enumerate(sorted_indices, start=1):
            rule = self.custom_rules[rule_index]
            row = ctk.CTkFrame(self.rule_list_frame, fg_color=self.COLORS["surface_alt"], corner_radius=6)
            row.grid(row=display_position - 1, column=0, sticky="ew", padx=2, pady=2)
            row.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                row,
                text=f"{display_position}. {self._rule_description(rule)}",
                font=("Segoe UI", 11),
                text_color=self.COLORS["text"],
                anchor="w",
                justify="left",
            ).grid(row=0, column=0, sticky="w", padx=8, pady=4)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=1, sticky="e", padx=4, pady=2)

            edit_btn = ctk.CTkButton(
                actions,
                text="Edit",
                image=self.icons.get("pencil", size=ICON_SIZE_COMPACT),
                compound="left",
                width=64,
                height=24,
                corner_radius=4,
                fg_color=self.COLORS["primary"],
                hover_color=self.COLORS["primary_hover"],
                font=("Segoe UI", 11),
                command=lambda idx=rule_index: self._start_edit_rule(idx),
            )
            edit_btn.grid(row=0, column=0, padx=(0, 4))

            delete_btn = ctk.CTkButton(
                actions,
                text="Delete",
                image=self.icons.get("trash-2", size=ICON_SIZE_COMPACT),
                compound="left",
                width=78,
                height=24,
                corner_radius=4,
                fg_color=self.COLORS["danger"],
                hover_color=self.COLORS["danger_hover"],
                font=("Segoe UI", 11),
                command=lambda idx=rule_index: self._delete_rule(idx),
            )
            delete_btn.grid(row=0, column=1)

    def _start_edit_rule(self, rule_index: int) -> None:
        """Load selected rule into the editor."""
        rule = self.custom_rules[rule_index]
        self.filename_var.set(rule.get("filename_contains", ""))
        self.extension_var.set(rule.get("extension", ""))
        self.target_directory_var.set(rule.get("target_directory", ""))
        self.edit_rule_index = rule_index
        self.add_or_update_btn.configure(text="Update", image=self.update_rule_icon)
        self.cancel_edit_btn.grid()  # Show cancel button
        self._set_rule_status("", is_error=False)
        self.filename_entry.focus_set()

    def _cancel_edit_mode(self) -> None:
        """Cancel edit mode and clear the editor."""
        self._clear_rule_editor()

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

            valid_rules, rule_error, normalized_rules = Validators.validate_custom_rules(self.custom_rules)
            if not valid_rules:
                messagebox.showerror("Invalid Rules", rule_error, parent=self.dialog)
                return

            self.config["application"]["auto_start"] = auto_start_value
            self.config["monitoring"].pop("monitor_interval_seconds", None)
            self.config["custom_rules"] = normalized_rules

            if self.on_save:
                self.on_save(self.config)
            
            self.dialog.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while saving settings: {str(e)}", parent=self.dialog)
            logger.error("Error occurred while saving settings: %s", str(e))

    def _reset_to_defaults(self) -> None:
        """Reset full configuration to default values and save immediately."""
        confirmed = messagebox.askyesno(
            "Reset Settings",
            "Reset all settings to defaults now? This will clear custom rules and restore default categories.",
            parent=self.dialog,
        )
        if not confirmed:
            return

        default_config = get_default_config_template()
        self.config = deepcopy(default_config)
        self.custom_rules = []
        self.auto_start_var.set(bool(self.config.get("application", {}).get("auto_start", False)))
        self._clear_rule_editor()
        self._refresh_rules_list()

        if self.on_save:
            self.on_save(self.config)

        messagebox.showinfo("Reset Complete", "Settings were reset to defaults.", parent=self.dialog)
        self.dialog.destroy()
        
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
        "monitoring": {}
    }
    SettingsDialog(root, current_config, save_settings)
    root.mainloop()