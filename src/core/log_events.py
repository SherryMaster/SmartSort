"""Structured log event helpers for SmartSort activity logging."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping


_SUCCESS_RE = re.compile(r"^SUCCESS:\s*(?P<source>.+?)\s*->\s*(?P<destination>.+)$")
_FAILED_RE = re.compile(
    r"^FAILED:\s*(?P<source>.+?)\s*->\s*(?P<destination>.+?)(?:\.\s*Reason:\s*(?P<reason>.+))?$"
)
_SORT_START_RE = re.compile(r"^Detected\s+(?P<count>\d+)\s+files?\s+to\s+sort\.?$", re.IGNORECASE)
_SORT_PROGRESS_RE = re.compile(
    r"^(?:(?P<index>\d+)\)\s*)?(?P<action>Moved|Failed)\s+(?P<source>.+?)\s*->\s*(?P<destination>.+?)(?:\.\s*Reason:\s*(?P<reason>.+))?$",
    re.IGNORECASE,
)
_SORT_RESULT_RE = re.compile(
    r"^Sort result:\s*scanned=(?P<scanned>\d+),\s*moved=(?P<moved>\d+),\s*failed=(?P<failed>\d+)$"
)


def _bold(value: str) -> str:
    return f"**{value}**" if value else value


def _coerce_timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            pass

    return datetime.now()


def _display_path(value: str, max_length: int = 56) -> str:
    if not value:
        return value
    if len(value) <= max_length:
        return value

    file_name = Path(value).name or value.split("\\")[-1] or value.split("/")[-1]
    if not file_name:
        return value[: max_length - 1] + "..."

    if len(file_name) >= max_length:
        return file_name[: max_length - 1] + "..."

    remaining = max_length - len(file_name) - 1
    left = max(0, remaining // 2)
    right = max(0, remaining - left)
    prefix = value[:left].rstrip("\\/ ")
    suffix = value[-right:].lstrip("\\/ ")

    if prefix and suffix:
        return f"{prefix}...{suffix}"
    if prefix:
        return f"{prefix}...{file_name}"
    if suffix:
        return f"...{suffix}"
    return file_name


def _display_name(value: str) -> str:
    if not value:
        return value
    return Path(value).name or value.split("\\")[-1] or value.split("/")[-1] or value


def _normalize_log_type(value: str) -> str:
    if value in {"success", "undo", "info", "error", "monitoring"}:
        return value
    return "info"


def _is_undoable_action(action_type: str, status: str) -> bool:
    return action_type in {"move", "copy", "delete"} and status == "success"


@dataclass(slots=True)
class LogEntry:
    """Structured activity log entry used by the dashboard and history dialog."""

    timestamp: datetime
    log_type: str
    action_label: str
    message: str
    raw_text: str = ""
    filename: str = ""
    source_path: str = ""
    destination_path: str = ""
    action_id: str = ""
    undoable: bool = False

    @property
    def display_timestamp(self) -> str:
        return self.timestamp.strftime("%H:%M:%S")

    @property
    def display_action_id(self) -> str:
        if not self.action_id:
            return ""
        if len(self.action_id) <= 8:
            return self.action_id
        return f"{self.action_id[:8]}..."

    @classmethod
    def from_text(cls, value: str, *, timestamp: datetime | None = None) -> "LogEntry":
        text = (value or "").strip()
        current_timestamp = timestamp or datetime.now()

        if match := _SORT_START_RE.match(text):
            count = match.group("count")
            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="MONITOR",
                message=f"Detected {count} files to sort.",
                raw_text=text,
            )

        if text.startswith("Monitoring Summary:"):
            formatted_lines = ["Monitoring Summary:"]
            for line in text.splitlines()[1:]:
                stripped = line.strip()
                if not stripped:
                    continue

                if match := re.match(r"^(?P<label>[A-Za-z ]+):\s*(?P<count>\d+)$", stripped):
                    label = match.group("label").strip()
                    count = match.group("count")
                    formatted_lines.append(f"{label}: {_bold(count)}")
                    continue

                formatted_lines.append(stripped)

            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="MONITOR",
                message="\n".join(formatted_lines),
                raw_text=text,
            )

        if text.startswith("Sorting Summary:"):
            formatted_lines = ["Sorting Summary:"]
            for line in text.splitlines()[1:]:
                stripped = line.strip()
                if not stripped:
                    continue

                if match := re.match(r"^(?P<count>\d+)\s+files?\s+added in\s+(?P<directory>.+)$", stripped, re.IGNORECASE):
                    count = match.group("count")
                    directory = match.group("directory").strip()
                    formatted_lines.append(f"{_bold(count)} files added in {_bold(directory)}")
                    continue

                if match := re.match(r"^(?P<count>\d+)\s+files?\s+failed to get sorted$", stripped, re.IGNORECASE):
                    count = match.group("count")
                    formatted_lines.append(f"{_bold(count)} files failed to get sorted")
                    continue

                formatted_lines.append(stripped)

            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="MONITOR",
                message="\n".join(formatted_lines),
                raw_text=text,
            )

        if match := _SORT_PROGRESS_RE.match(text):
            index = match.group("index")
            action = match.group("action").strip().lower()
            source = match.group("source").strip()
            destination = match.group("destination").strip()
            reason = (match.group("reason") or "").strip()
            source_name = _display_name(source)
            destination_name = _display_name(destination)
            prefix = f"{index}) " if index else ""
            message = f"{prefix}{action.title()} {_bold(source_name)} -> {_bold(destination_name)}"
            if reason:
                message = f"{message}"
            return cls(
                timestamp=current_timestamp,
                log_type="success" if action == "moved" else "error",
                action_label="SUCCESS" if action == "moved" else "ERROR",
                message=message,
                raw_text=text,
                filename=source_name,
                source_path=source,
                destination_path=destination,
            )

        if match := _SUCCESS_RE.match(text):
            source = match.group("source").strip()
            destination = match.group("destination").strip()
            source_name = _display_name(source)
            destination_name = _display_path(destination)
            return cls(
                timestamp=current_timestamp,
                log_type="success",
                action_label="SUCCESS",
                message=f"Moved {source_name} to {destination_name}.",
                raw_text=text,
                filename=source_name,
                source_path=source,
                destination_path=destination,
            )

        if match := _FAILED_RE.match(text):
            source = match.group("source").strip()
            destination = match.group("destination").strip()
            reason = (match.group("reason") or "").strip()
            source_name = _display_name(source)
            destination_name = _display_path(destination)
            message = f"Failed to move {source_name} to {destination_name}."
            if reason:
                message = f"{message} {reason}"
            return cls(
                timestamp=current_timestamp,
                log_type="error",
                action_label="ERROR",
                message=message,
                raw_text=text,
                filename=source_name,
                source_path=source,
                destination_path=destination,
            )

        if match := _SORT_RESULT_RE.match(text):
            scanned = match.group("scanned")
            moved = match.group("moved")
            failed = match.group("failed")
            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="INFO",
                message=f"Sort summary: {scanned} scanned, {moved} moved, {failed} failed.",
                raw_text=text,
            )

        lowered = text.lower()
        if lowered.startswith("monitoring started") or lowered.startswith("monitoring stopped"):
            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="MONITOR",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("running manual sort"):
            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="MONITOR",
                message="Running manual sort...",
                raw_text=text,
            )

        if lowered.startswith("smartsort started"):
            return cls(
                timestamp=current_timestamp,
                log_type="info",
                action_label="INFO",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("folder selected:"):
            folder = text.split(":", 1)[1].strip()
            return cls(
                timestamp=current_timestamp,
                log_type="info",
                action_label="INFO",
                message=f"Folder selected: {_display_path(folder)}",
                raw_text=text,
                destination_path=folder,
            )

        if lowered.startswith("invalid folder:") or lowered.startswith("please select a valid folder first:"):
            return cls(
                timestamp=current_timestamp,
                log_type="error",
                action_label="ERROR",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("monitoring blocked:") or lowered.startswith("manual sort blocked:"):
            return cls(
                timestamp=current_timestamp,
                log_type="error",
                action_label="ERROR",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("settings saved") or lowered.startswith("use folder picker"):
            return cls(
                timestamp=current_timestamp,
                log_type="info",
                action_label="INFO",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("settings rejected") or lowered.startswith("failed to start monitoring"):
            return cls(
                timestamp=current_timestamp,
                log_type="error",
                action_label="ERROR",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("file removed:"):
            return cls(
                timestamp=current_timestamp,
                log_type="monitoring",
                action_label="MONITOR",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("no actions to undo"):
            return cls(
                timestamp=current_timestamp,
                log_type="info",
                action_label="UNDO",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("undo failed:"):
            return cls(
                timestamp=current_timestamp,
                log_type="error",
                action_label="ERROR",
                message=text,
                raw_text=text,
            )

        if lowered.startswith("✓ undid move:") or lowered.startswith("undid move:"):
            filename = ""
            destination = ""
            parts = text.split("restored", 1)
            if len(parts) == 2:
                restored_part = parts[1].strip()
                if " from " in restored_part:
                    filename, destination = restored_part.split(" from ", 1)
            filename = _display_name(filename.strip())
            destination = _display_path(destination.strip())
            message = f"Restored {filename} to {destination}." if filename else text
            return cls(
                timestamp=current_timestamp,
                log_type="undo",
                action_label="UNDO",
                message=message,
                raw_text=text,
                filename=filename,
                destination_path=destination,
            )

        return cls(
            timestamp=current_timestamp,
            log_type="info",
            action_label="INFO",
            message=text or "",
            raw_text=text,
        )

    @classmethod
    def from_history_record(cls, record: Mapping[str, Any]) -> "LogEntry":
        timestamp = _coerce_timestamp(record.get("timestamp"))
        action_type = str(record.get("action_type", "move")).strip() or "move"
        source_path = str(record.get("source_path", ""))
        destination_path = str(record.get("destination_path", ""))
        status = _normalize_log_type(str(record.get("status", "success")).strip().lower())
        action_id = str(record.get("id", "")).strip()
        filename = _display_name(source_path)
        undoable = _is_undoable_action(action_type, status)

        if action_type == "move":
            destination_name = _display_path(destination_path)
            message = f"Moved {filename} to {destination_name}."
            action_label = "SUCCESS" if status == "success" else action_type.upper()
            return cls(
                timestamp=timestamp,
                log_type=status,
                action_label=action_label,
                message=message,
                raw_text=message,
                filename=filename,
                source_path=source_path,
                destination_path=destination_path,
                action_id=action_id,
                undoable=undoable,
            )

        action_label = action_type.upper()
        message = f"{action_label.title()}: {filename}"
        return cls(
            timestamp=timestamp,
            log_type=status,
            action_label=action_label,
            message=message,
            raw_text=message,
            filename=filename,
            source_path=source_path,
            destination_path=destination_path,
            action_id=action_id,
            undoable=undoable,
        )


def normalize_log_entry(entry: Any) -> LogEntry:
    if isinstance(entry, LogEntry):
        return entry

    if isinstance(entry, Mapping):
        if "message" in entry:
            return LogEntry.from_text(str(entry.get("message", "")))
        return LogEntry.from_history_record(entry)

    return LogEntry.from_text(str(entry))
