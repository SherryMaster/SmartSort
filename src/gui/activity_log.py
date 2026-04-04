"""Reusable structured activity log widgets for SmartSort."""

from __future__ import annotations

import math
import tkinter as tk
from typing import Callable, Sequence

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

    def __init__(self, parent: tk.Widget, entry: LogEntry, on_click: Callable[[LogEntry], None] | None = None) -> None:
        style = ACTIVITY_LOG_STYLES[entry.log_type]
        super().__init__(
            parent,
            fg_color=style["bg"],
            corner_radius=8,
            border_width=0,
        )
        self.entry = entry
        self._on_click = on_click
        self._clickable = bool(on_click and entry.undoable and entry.action_id)
        self._base_color = style["bg"]
        self._hover_color = ACTIVITY_LOG_HOVER
        self._separator = None
        self.grid_columnconfigure(3, weight=1)
        self.grid_columnconfigure(4, weight=0)

        self._icon_manager = IconManager()
        self._icon = self._icon_manager.get(
            ACTIVITY_LOG_TYPE_TO_ICON[entry.log_type],
            size=14,
            stroke=style["accent"],
            stroke_width=2.25,
        )

        bubble = ctk.CTkFrame(
            self,
            width=20,
            height=20,
            corner_radius=10,
            fg_color=style["bubble"],
        )
        bubble.grid(row=0, column=0, rowspan=2, sticky="n", padx=(8, 8), pady=8)
        bubble.grid_propagate(False)

        ctk.CTkLabel(
            bubble,
            text="",
            image=self._icon,
            width=14,
            height=14,
            fg_color="transparent",
        ).place(relx=0.5, rely=0.5, anchor="center")

        self.timestamp_label = ctk.CTkLabel(
            self,
            text=entry.display_timestamp,
            font=ACTIVITY_LOG_MONO_FONT,
            text_color=ACTIVITY_LOG_TIMESTAMP_COLOR,
            width=64,
            anchor="w",
        )
        self.timestamp_label.grid(row=0, column=1, sticky="nw", pady=(8, 0))

        self.badge = ctk.CTkLabel(
            self,
            text=entry.action_label,
            font=ACTIVITY_LOG_BADGE_FONT,
            text_color=style["accent"],
            fg_color=style["badge_bg"],
            corner_radius=999,
            padx=8,
            pady=2,
        )
        self.badge.grid(row=0, column=2, sticky="nw", padx=(8, 0), pady=(7, 0))

        action_id_text = f"Action ID: {entry.display_action_id}" if self._clickable else "Not undoable"
        action_id_color = "#1D4ED8" if self._clickable else "#64748B"
        self.action_id_label = ctk.CTkLabel(
            self,
            text=action_id_text,
            font=ACTIVITY_LOG_BADGE_FONT,
            text_color=action_id_color,
            fg_color="#DBEAFE" if self._clickable else "#E2E8F0",
            corner_radius=999,
            padx=8,
            pady=2,
        )
        self.action_id_label.grid(row=0, column=4, sticky="ne", padx=(8, 8), pady=(7, 0))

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
            cursor="arrow",
            takefocus=0,
            exportselection=False,
        )
        self.message_box.grid(row=0, column=3, rowspan=2, sticky="nsew", padx=(8, 8), pady=(6, 8))
        self.message_box.configure(state="normal")
        rendered_message = self._render_message(entry)
        self.message_box.insert("1.0", rendered_message)
        self.message_box.tag_configure(
            "filename",
            font=(ACTIVITY_LOG_BASE_FONT[0], ACTIVITY_LOG_BASE_FONT[1], "bold"),
            foreground="#1E293B",
        )
        self._highlight_filename(entry)
        self.message_box.configure(state="disabled", cursor="hand2" if self._clickable else "arrow")
        if self._clickable:
            self.message_box.bind("<Button-1>", self._handle_click)
        else:
            self.message_box.bind("<Button-1>", lambda _event: "break")
        self.message_box.bind("<B1-Motion>", lambda _event: "break")
        self.message_box.bind("<Double-Button-1>", lambda _event: "break")
        self.message_box.bind("<Triple-Button-1>", lambda _event: "break")

        self._hover_targets = (self, bubble, self.timestamp_label, self.badge, self.action_id_label, self.message_box)
        for widget in self._hover_targets:
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

        if self._clickable:
            for widget in (self, bubble, self.timestamp_label, self.badge, self.action_id_label):
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", self._handle_click)
            self.configure(border_width=1, border_color="#93C5FD")

    def _handle_click(self, _event: tk.Event | None = None) -> str:
        if self._clickable and self._on_click:
            self._on_click(self.entry)
        return "break"

    def _estimate_height(self, message: str) -> int:
        line_count = max(1, math.ceil(len(message) / 88))
        return min(3, line_count)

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

    def _on_enter(self, _event: tk.Event) -> None:
        if not self._clickable:
            return
        self.configure(fg_color=self._hover_color)
        self.message_box.configure(bg=self._hover_color)

    def _on_leave(self, _event: tk.Event) -> None:
        if not self._clickable:
            return
        self.configure(fg_color=self._base_color)
        self.message_box.configure(bg=self._base_color)

    def set_separator(self, visible: bool) -> None:
        if visible:
            if self._separator is None:
                self._separator = ctk.CTkFrame(self, height=1, fg_color=ACTIVITY_LOG_BORDER, corner_radius=0)
                self._separator.grid(row=2, column=1, columnspan=3, sticky="ew", padx=(0, 8), pady=(0, 0))
        elif self._separator is not None:
            self._separator.destroy()
            self._separator = None


class ActivityLogList(ctk.CTkScrollableFrame):
    """Scrollable list container for structured activity log rows."""

    def __init__(self, parent: tk.Widget, *, height: int = 260, on_row_click: Callable[[LogEntry], None] | None = None) -> None:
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
        self._on_row_click = on_row_click

    def clear(self) -> None:
        for row in self._rows:
            row.destroy()
        self._rows.clear()

    def set_entries(self, entries: Sequence[object]) -> None:
        normalized_entries = [normalize_log_entry(entry) for entry in entries]
        self.clear()
        previous_row: ActivityLogRow | None = None
        for normalized in normalized_entries:
            row = ActivityLogRow(self, normalized, on_click=self._on_row_click)
            row.grid(row=len(self._rows), column=0, sticky="ew", padx=0, pady=(0, 4))
            if previous_row is not None:
                previous_row.set_separator(True)
            self._rows.append(row)
            previous_row = row

        if previous_row is not None:
            previous_row.set_separator(False)

        self._scroll_to_bottom()

    def append_entry(self, entry: object) -> None:
        normalized = normalize_log_entry(entry)
        row = ActivityLogRow(self, normalized, on_click=self._on_row_click)
        row.grid(row=len(self._rows), column=0, sticky="ew", padx=0, pady=(0, 4))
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
