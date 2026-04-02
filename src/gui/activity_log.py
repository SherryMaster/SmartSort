"""Reusable structured activity log widgets for SmartSort."""

from __future__ import annotations

import math
import tkinter as tk
from typing import Sequence

import customtkinter as ctk

from core.log_events import LogEntry, normalize_log_entry
from gui.theme import (
    ACTIVITY_LOG_BG,
    ACTIVITY_LOG_BORDER,
    ACTIVITY_LOG_HOVER,
    ACTIVITY_LOG_MESSAGE_COLOR,
    ACTIVITY_LOG_SCROLLBAR_BUTTON,
    ACTIVITY_LOG_SCROLLBAR_BUTTON_HOVER,
    ACTIVITY_LOG_SCROLLBAR_TRACK,
    ACTIVITY_LOG_STYLES,
    ACTIVITY_LOG_TIMESTAMP_COLOR,
    ACTIVITY_LOG_TYPE_TO_ICON,
    ACTIVITY_LOG_BADGE_FONT,
    ACTIVITY_LOG_BASE_FONT,
    ACTIVITY_LOG_MONO_FONT,
)
from gui.theme import IconManager


def _truncate_middle(value: str, max_length: int = 56) -> str:
    if len(value) <= max_length:
        return value

    if max_length <= 5:
        return value[:max_length]

    filename = value.split("\\")[-1].split("/")[-1]
    if len(filename) >= max_length:
        return filename[: max_length - 1] + "..."

    remaining = max_length - len(filename) - 1
    left = max(0, remaining // 2)
    right = max(0, remaining - left)
    prefix = value[:left].rstrip("\\/ ")
    suffix = value[-right:].lstrip("\\/ ")

    if prefix and suffix:
        return f"{prefix}...{suffix}"
    if prefix:
        return f"{prefix}...{filename}"
    if suffix:
        return f"...{suffix}"
    return filename


class ActivityLogRow(ctk.CTkFrame):
    """Single structured activity log row."""

    def __init__(self, parent: tk.Widget, entry: LogEntry) -> None:
        style = ACTIVITY_LOG_STYLES[entry.log_type]
        super().__init__(
            parent,
            fg_color=style["bg"],
            corner_radius=10,
            border_width=0,
        )
        self.entry = entry
        self._base_color = style["bg"]
        self._hover_color = ACTIVITY_LOG_HOVER
        self._separator = None
        self.grid_columnconfigure(3, weight=1)

        self._icon_manager = IconManager()
        self._icon = self._icon_manager.get(
            ACTIVITY_LOG_TYPE_TO_ICON[entry.log_type],
            size=16,
            stroke=style["accent"],
            stroke_width=2.25,
        )

        bubble = ctk.CTkFrame(
            self,
            width=24,
            height=24,
            corner_radius=12,
            fg_color=style["bubble"],
        )
        bubble.grid(row=0, column=0, rowspan=2, sticky="n", padx=(12, 10), pady=12)
        bubble.grid_propagate(False)

        ctk.CTkLabel(
            bubble,
            text="",
            image=self._icon,
            width=16,
            height=16,
            fg_color="transparent",
        ).place(relx=0.5, rely=0.5, anchor="center")

        self.timestamp_label = ctk.CTkLabel(
            self,
            text=entry.display_timestamp,
            font=ACTIVITY_LOG_MONO_FONT,
            text_color=ACTIVITY_LOG_TIMESTAMP_COLOR,
            width=70,
            anchor="w",
        )
        self.timestamp_label.grid(row=0, column=1, sticky="nw", pady=(13, 0))

        self.badge = ctk.CTkLabel(
            self,
            text=entry.action_label,
            font=ACTIVITY_LOG_BADGE_FONT,
            text_color=style["accent"],
            fg_color=style["badge_bg"],
            corner_radius=999,
            padx=10,
            pady=4,
        )
        self.badge.grid(row=0, column=2, sticky="nw", padx=(10, 0), pady=(11, 0))

        self.message_box = tk.Text(
            self,
            height=self._estimate_height(entry.message),
            wrap="word",
            bd=0,
            highlightthickness=0,
            relief="flat",
            bg=style["bg"],
            fg=ACTIVITY_LOG_MESSAGE_COLOR,
            insertbackground=ACTIVITY_LOG_MESSAGE_COLOR,
            selectbackground="#BFDBFE",
            selectforeground=ACTIVITY_LOG_MESSAGE_COLOR,
            font=ACTIVITY_LOG_BASE_FONT,
            padx=0,
            pady=0,
        )
        self.message_box.grid(row=0, column=3, rowspan=2, sticky="nsew", padx=(12, 12), pady=(10, 11))
        rendered_message = self._render_message(entry)
        self.message_box.insert("1.0", rendered_message)
        self.message_box.tag_configure(
            "filename",
            font=(ACTIVITY_LOG_BASE_FONT[0], ACTIVITY_LOG_BASE_FONT[1], "bold"),
            foreground="#1E293B",
        )
        self._highlight_filename(entry)
        self.message_box.configure(cursor="arrow")
        self.message_box.bind("<Key>", lambda _event: "break")
        self.message_box.bind("<<Paste>>", lambda _event: "break")
        self.message_box.bind("<Control-a>", self._select_all)
        self.message_box.bind("<Button-1>", self._focus_message)

        self._hover_targets = (self, bubble, self.timestamp_label, self.badge, self.message_box)
        for widget in self._hover_targets:
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _estimate_height(self, message: str) -> int:
        line_count = max(1, math.ceil(len(message) / 76))
        return min(4, line_count)

    def _render_message(self, entry: LogEntry) -> str:
        if entry.log_type == "success" and entry.filename and entry.destination_path:
            return f"Moved {entry.filename} to {_truncate_middle(entry.destination_path)}."
        if entry.log_type == "undo" and entry.filename and entry.destination_path:
            return f"Restored {entry.filename} to {_truncate_middle(entry.destination_path)}."
        return entry.message

    def _highlight_filename(self, entry: LogEntry) -> None:
        if not entry.filename:
            return

        start_index = "1.0"
        while True:
            found_index = self.message_box.search(entry.filename, start_index, stopindex="end")
            if not found_index:
                break
            end_index = f"{found_index}+{len(entry.filename)}c"
            self.message_box.tag_add("filename", found_index, end_index)
            start_index = end_index

    def _select_all(self, _event: tk.Event) -> str:
        self.message_box.tag_add("sel", "1.0", "end-1c")
        self.message_box.mark_set("insert", "end-1c")
        return "break"

    def _focus_message(self, _event: tk.Event) -> None:
        self.message_box.focus_set()

    def _on_enter(self, _event: tk.Event) -> None:
        self.configure(fg_color=self._hover_color)
        self.message_box.configure(bg=self._hover_color)

    def _on_leave(self, _event: tk.Event) -> None:
        self.configure(fg_color=self._base_color)
        self.message_box.configure(bg=self._base_color)

    def set_separator(self, visible: bool) -> None:
        if visible:
            if self._separator is None:
                self._separator = ctk.CTkFrame(self, height=1, fg_color=ACTIVITY_LOG_BORDER, corner_radius=0)
                self._separator.grid(row=2, column=1, columnspan=3, sticky="ew", padx=(2, 12), pady=(0, 0))
        elif self._separator is not None:
            self._separator.destroy()
            self._separator = None


class ActivityLogList(ctk.CTkScrollableFrame):
    """Scrollable list container for structured activity log rows."""

    def __init__(self, parent: tk.Widget, *, height: int = 260) -> None:
        super().__init__(
            parent,
            fg_color=ACTIVITY_LOG_BG,
            corner_radius=0,
            border_width=0,
            height=height,
            scrollbar_fg_color=ACTIVITY_LOG_SCROLLBAR_TRACK,
            scrollbar_button_color=ACTIVITY_LOG_SCROLLBAR_BUTTON,
            scrollbar_button_hover_color=ACTIVITY_LOG_SCROLLBAR_BUTTON_HOVER,
        )
        # Keep scrollbar slim to match UI spec.
        self._scrollbar.configure(width=6)
        self.grid_columnconfigure(0, weight=1)
        self._rows: list[ActivityLogRow] = []

    def clear(self) -> None:
        for row in self._rows:
            row.destroy()
        self._rows.clear()

    def set_entries(self, entries: Sequence[object]) -> None:
        self.clear()
        for entry in entries:
            self.append_entry(entry)

    def append_entry(self, entry: object) -> None:
        normalized = normalize_log_entry(entry)
        row = ActivityLogRow(self, normalized)
        row.grid(row=len(self._rows), column=0, sticky="ew", padx=0, pady=(0, 8))
        if self._rows:
            self._rows[-1].set_separator(True)
        self._rows.append(row)
        self._rows[-1].set_separator(False)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self) -> None:
        self.update_idletasks()
        canvas = getattr(self, "_parent_canvas", None)
        if canvas is not None:
            canvas.yview_moveto(1.0)
