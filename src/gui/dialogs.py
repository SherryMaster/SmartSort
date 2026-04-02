"""
Dialog Windows - Confirmation and info dialogs.
"""

import customtkinter as ctk
from typing import Callable

from gui.theme import COLORS, ICON_SIZE_BUTTON, IconManager

class UndoConfirmDialog:
    """Confirmation dialog for undo operations."""
    
    def __init__(self, parent, action_description: str,
                 on_confirm: Callable):
        """Initialize undo confirm dialog."""
        self.result = False
        icons = IconManager()

        dialog = ctk.CTkToplevel(parent)
        dialog.title("Confirm Undo")
        dialog.geometry("440x240")
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg"])

        dialog.transient(parent)
        dialog.lift()
        dialog.grab_set()
        dialog.focus_force()

        def _close_dialog():
            try:
                dialog.grab_release()
            except Exception:
                pass
            dialog.destroy()

        dialog.protocol("WM_DELETE_WINDOW", _close_dialog)
        
        frame = ctk.CTkFrame(
            dialog,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color="#D9E0E7",
        )
        frame.pack(fill="both", expand=True, padx=14, pady=14)

        ctk.CTkLabel(
            frame,
            text="Undo Last Action",
            font=("Segoe UI", 18, "bold"),
            text_color=COLORS["text"],
        ).pack(anchor="w", padx=16, pady=(14, 4))

        msg_label = ctk.CTkLabel(
            frame,
            text=f"This will revert the following operation:\n\n{action_description}",
            font=("Segoe UI", 12),
            justify="left",
            anchor="w",
            text_color=COLORS["muted"],
        )
        msg_label.pack(fill="x", padx=16, pady=(0, 16))

        button_frame = ctk.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=16, pady=(0, 14))
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        confirm_btn = ctk.CTkButton(
            button_frame,
            text="Undo",
            image=icons.get("undo-2", size=ICON_SIZE_BUTTON),
            compound="left",
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=36,
            corner_radius=10,
            font=("Segoe UI", 12, "bold"),
            command=lambda: self._confirm(_close_dialog, on_confirm)
        )
        confirm_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        
        dialog.after(10, confirm_btn.focus_set)

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            image=icons.get("x", size=ICON_SIZE_BUTTON),
            compound="left",
            fg_color=COLORS["danger"],
            hover_color=COLORS["danger_hover"],
            height=36,
            corner_radius=10,
            font=("Segoe UI", 12),
            command=_close_dialog
        )
        cancel_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    
    def _confirm(self, close_dialog, callback):
        """Handle confirm."""
        self.result = True
        if callback:
            callback()
        close_dialog()

class LogViewerDialog:
    """Dialog for viewing detailed logs."""
    
    def __init__(self, parent, log_entries: list):
        """Initialize log viewer dialog."""
        icons = IconManager()
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Action History")
        dialog.geometry("760x520")
        dialog.configure(fg_color=COLORS["bg"])
        
        dialog.transient(parent)
        dialog.lift()
        dialog.grab_set()
        dialog.focus_force()

        def _close_dialog():
            try:
                dialog.grab_release()
            except Exception:
                pass
            dialog.destroy()

        dialog.protocol("WM_DELETE_WINDOW", _close_dialog)

        main = ctk.CTkFrame(
            dialog,
            fg_color=COLORS["surface"],
            corner_radius=14,
            border_width=1,
            border_color="#D9E0E7",
        )
        main.pack(fill="both", expand=True, padx=18, pady=18)

        title_label = ctk.CTkLabel(
            main,
            text="Recent Actions",
            font=("Segoe UI", 18, "bold"),
            text_color=COLORS["text"],
        )
        title_label.pack(anchor="w", padx=14, pady=(14, 2))

        subtitle = ctk.CTkLabel(
            main,
            text="Most recent first",
            font=("Segoe UI", 11),
            text_color=COLORS["muted"],
        )
        subtitle.pack(anchor="w", padx=14, pady=(0, 10))

        text_box = ctk.CTkTextbox(
            main,
            state="disabled",
            fg_color="#F8FAFC",
            border_width=1,
            border_color="#DDE4EC",
            text_color="#213547",
            corner_radius=8,
            font=("Consolas", 11),
        )
        text_box.pack(fill="both", expand=True, padx=14, pady=(0, 10))

        text_box.configure(state="normal")
        for entry in reversed(log_entries):
            text_box.insert("end", f"{entry}\n")
        text_box.configure(state="disabled")

        close_btn = ctk.CTkButton(
            main,
            text="Close",
            image=icons.get("check", size=ICON_SIZE_BUTTON),
            compound="left",
            command=_close_dialog,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=36,
            corner_radius=10,
            font=("Segoe UI", 12),
        )
        close_btn.pack(anchor="e", padx=14, pady=(0, 14))
        
        dialog.after(10, close_btn.focus_set)


if __name__ == "__main__":
    
    # NOTE: comment out on of the examples below to test each dialog separately.
    
    # Example usage for undo confirm dialog
    # def dummy_undo_action():
    #     print("Undo action executed!")
        
    # root = ctk.CTk()
    # UndoConfirmDialog(root, "Moved 'example.txt' to 'Documents/'", dummy_undo_action)
    # root.mainloop()
    
    # Example usage for log viewer dialog
    import random
    import datetime
    root = ctk.CTk()
    sample_logs = [
        f"{datetime.datetime.now() - datetime.timedelta(minutes=i)}: Moved file 'example_{i}.txt' to 'Documents/'"
        for i in range(1, 21)
    ]
    LogViewerDialog(root, sample_logs)
    root.mainloop()