"""
Dialog Windows - Confirmation and info dialogs.
"""

import customtkinter as ctk
from typing import Callable

class UndoConfirmDialog:
    """Confirmation dialog for undo operations."""
    
    def __init__(self, parent, action_description: str,
                 on_confirm: Callable):
        """Initialize undo confirm dialog."""
        self.result = False

        dialog = ctk.CTkToplevel(parent)
        dialog.title("Confirm Undo")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        
        # Message
        msg_label = ctk.CTkLabel(
            dialog,
            text=f"Undo this action?\n\n{action_description}",
            font=("Arial", 11)
        )
        msg_label.pack(pady=20, padx=20)
        
        # Buttons
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=20)

        confirm_btn = ctk.CTkButton(
            button_frame,
            text="Undo",
            fg_color="green",
            command=lambda: self._confirm(dialog, on_confirm)
        )
        confirm_btn.pack(side="left", padx=5)

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            fg_color="gray",
            command=dialog.destroy
        )
        cancel_btn.pack(side="left", padx=5)
    
    def _confirm(self, dialog, callback):
        """Handle confirm."""
        self.result = True
        if callback:
            callback()
        dialog.destroy()

class LogViewerDialog:
    """Dialog for viewing detailed logs."""

    def __init__(self, parent, log_entries: list):
        """Initialize log viewer dialog."""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Action History")
        dialog.geometry("600x400")
    
        # Title
        title_label = ctk.CTkLabel(
            dialog,
            text="Recent Actions (Most Recent First)",
            font=("Arial", 12, "bold")
        )
        title_label.pack(pady=10)

        # Text box with scrollbar
        text_box = ctk.CTkTextbox(dialog, state="disabled")
        text_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Populate with entries
        text_box.configure(state="normal")
        for entry in reversed(log_entries):
            text_box.insert("end", f"{entry}\n")
        text_box.configure(state="disabled")

        # Close button
        close_btn = ctk.CTkButton(dialog, text="Close", command=dialog.destroy)
        close_btn.pack(pady=10)


if __name__ == "__main__":
    
    # NOTE: comment out on of the examples below to test each dialog separately.
    
    # Example usage for undo confirm dialog
    def dummy_undo_action():
        print("Undo action executed!")
        
    root = ctk.CTk()
    UndoConfirmDialog(root, "Moved 'example.txt' to 'Documents/'", dummy_undo_action)
    root.mainloop()
    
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