"""Reusable structured activity log widgets for SmartSort."""

from __future__ import annotations

import math
import re
import tkinter as tk
import tkinter.font as tkfont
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
        self.grid_columnconfigure(2, weight=1)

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
        bubble.grid(row=0, column=0, sticky="w", padx=(8, 8), pady=8)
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
            width=56,
            anchor="w",
        )
        self.timestamp_label.grid(row=0, column=1, sticky="w", pady=6)

        self.badge = ctk.CTkLabel(
            self,
            text=entry.action_label,
            font=ACTIVITY_LOG_BADGE_FONT,
            text_color=style["accent"],
            fg_color=style["badge_bg"],
            corner_radius=999,
            padx=6,
            pady=1,
        )
        self.badge.grid(row=0, column=3, sticky="e", padx=(6, 8), pady=6)

        self.message_box = tk.Text(
            self,
            height=1,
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
        self.message_box.grid(row=0, column=2, sticky="nsew", padx=(6, 8), pady=6)
        self.message_box.configure(state="normal")
        rendered_message = self._render_message(entry)
        self._insert_formatted_message(rendered_message)
        self.message_box.tag_configure(
            "bold",
            font=(ACTIVITY_LOG_BASE_FONT[0], ACTIVITY_LOG_BASE_FONT[1], "bold"),
            foreground="#1E293B",
        )
        self.message_box.tag_configure(
            "filename",
            font=(ACTIVITY_LOG_BASE_FONT[0], ACTIVITY_LOG_BASE_FONT[1], "bold"),
            foreground="#1E293B",
        )
        self.message_box.configure(state="disabled", cursor="hand2" if self._clickable else "arrow")
        if "**" not in rendered_message:
            self._highlight_filename(entry)
        if self._clickable:
            self.message_box.bind("<Button-1>", self._handle_click)
        else:
            self.message_box.bind("<Button-1>", lambda _event: "break")
        self.message_box.bind("<B1-Motion>", lambda _event: "break")
        self.message_box.bind("<Double-Button-1>", lambda _event: "break")
        self.message_box.bind("<Triple-Button-1>", lambda _event: "break")

        self._hover_targets = (self, bubble, self.timestamp_label, self.badge, self.message_box)
        for widget in self._hover_targets:
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

        self.message_box.bind("<Configure>", self._on_message_configure)
        self.bind("<Configure>", self._on_message_configure)
        self.after_idle(self._sync_message_height)

        if self._clickable:
            for widget in (self, bubble, self.timestamp_label, self.badge):
                widget.configure(cursor="hand2")
                widget.bind("<Button-1>", self._handle_click)

    def _handle_click(self, _event: tk.Event | None = None) -> str:
        if self._clickable and self._on_click:
            self._on_click(self.entry)
        return "break"

    def _render_message(self, entry: LogEntry) -> str:
        return entry.message

    def _insert_formatted_message(self, message: str) -> None:
        pattern = re.compile(r"\*\*(.+?)\*\*", re.DOTALL)
        position = 0

        for match in pattern.finditer(message):
            if match.start() > position:
                self.message_box.insert("end", message[position:match.start()])
            self.message_box.insert("end", match.group(1), ("bold",))
            position = match.end()

        if position < len(message):
            self.message_box.insert("end", message[position:])

    def _sync_message_height(self) -> None:
        if not self.winfo_exists() or not self.message_box.winfo_exists():
            return

        width = self.message_box.winfo_width()
        if width <= 1:
            self.after(16, self._sync_message_height)
            return

        try:
            self.message_box.update_idletasks()
            text_font = tkfont.Font(font=self.message_box.cget("font"))
            padding_x = int(self.message_box.cget("padx") or 0)
            available_width = max(1, width - (padding_x * 2))
            height = self._calculate_wrapped_height(self.message_box.get("1.0", "end-1c"), text_font, available_width)
        except Exception:
            height = self._fallback_height(self.message_box.get("1.0", "end-1c"))

        height = max(1, height)
        if int(self.message_box.cget("height")) != height:
            self.message_box.configure(height=height)

    def _calculate_wrapped_height(self, message: str, text_font: tkfont.Font, available_width: int) -> int:
        total_lines = 0
        paragraphs = message.splitlines() or [message]

        for paragraph in paragraphs:
            if not paragraph:
                total_lines += 1
                continue

            total_lines += self._count_wrapped_lines(paragraph, text_font, available_width)

        return total_lines or 1

    def _count_wrapped_lines(self, paragraph: str, text_font: tkfont.Font, available_width: int) -> int:
        line_count = 1
        current_width = 0

        for token in re.split(r"(\s+)", paragraph):
            if not token:
                continue

            token_width = text_font.measure(token)
            if token.isspace():
                if current_width == 0:
                    continue
                current_width += token_width
                continue

            if current_width and current_width + token_width > available_width:
                line_count += 1
                current_width = 0

            if token_width <= available_width:
                current_width += token_width
                continue

            for character in token:
                character_width = text_font.measure(character)
                if current_width and current_width + character_width > available_width:
                    line_count += 1
                    current_width = 0

                current_width += character_width
                if current_width >= available_width:
                    line_count += 1
                    current_width = 0

        return line_count

    def _on_message_configure(self, _event: tk.Event) -> None:
        self.after_idle(self._sync_message_height)

    def _fallback_height(self, message: str) -> int:
        line_count = 0
        for paragraph in message.splitlines() or [message]:
            if not paragraph:
                line_count += 1
                continue
            line_count += max(1, math.ceil(len(paragraph) / 94))
        return max(1, line_count)

    def _highlight_filename(self, entry: LogEntry) -> None:
        if not entry.filename:
            return

        if "**" in entry.message:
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
                self._separator.grid(row=1, column=1, columnspan=3, sticky="ew", padx=(0, 8), pady=(0, 1))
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
