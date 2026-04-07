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
    r"^(?:(?P<index>\d+)\)\s*)?(?P<action>Moved|Failed|Skipped)\s+(?P<source>.+?)\s*->\s*(?P<destination>.+?)(?:\.\s*Reason:\s*(?P<reason>.+))?$",
    re.IGNORECASE,
)
_SORT_RESULT_RE = re.compile(
    r"^Sort result:\s*scanned=(?P<scanned>\d+),\s*moved=(?P<moved>\d+),\s*failed=(?P<failed>\d+)$"
)
_UNDO_RESULT_RE = re.compile(r"^Undo action\s+(?P<status>Success|Failed):\s*(?P<action>.+)$", re.IGNORECASE)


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


def _display_destination(value: str) -> str:
    if not value:
        return value

    destination = Path(value)
    if destination.suffix and destination.parent and destination.parent.name:
        return destination.parent.name

    return _display_name(value) or _display_path(value)


def _emphasize(value: str, emphasized: bool) -> str:
    return _bold(value) if emphasized else value


def _format_transition(verb: str, source_path: str, destination_path: str, *, emphasized: bool) -> str:
    source_name = _display_name(source_path)
    destination_name = _display_destination(destination_path)
    return f"{verb} {_emphasize(source_name, emphasized)} -> {_emphasize(destination_name, emphasized)}"


def format_action_description(action_type: str, source_path: str, destination_path: str) -> str:
    normalized = (action_type or "").strip().lower()
    if normalized == "move":
        return _format_transition("Moved", source_path, destination_path, emphasized=False)
    if normalized == "copy":
        return _format_transition("Copied", source_path, destination_path, emphasized=False)
    if normalized == "delete":
        return f"Deleted {_display_name(source_path)}"
    return f"{normalized.title()}: {_display_name(source_path)}"


def format_undo_result_message(success: bool, action_description: str) -> str:
    status = "Success" if success else "Failed"
    return f"Undo action {status}: {action_description}"


def _normalize_log_type(value: str) -> str:
    if value in {"success", "undo", "info", "error", "monitoring", "skipped"}:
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

                if match := re.match(r"^(?P<count>\d+)\s+files?\s+skipped$", stripped, re.IGNORECASE):
                    count = match.group("count")
                    formatted_lines.append(f"{_bold(count)} files skipped")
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
            prefix = f"{index}) " if index else ""
            message = f"{prefix}{_format_transition(action.title(), source, destination, emphasized=True)}"
            if reason and action in {"failed", "skipped"}:
                message = f"{message}. Reason: {reason}"
            log_type = "success" if action == "moved" else ("skipped" if action == "skipped" else "error")
            action_label = "SUCCESS" if action == "moved" else ("SKIPPED" if action == "skipped" else "ERROR")
            return cls(
                timestamp=current_timestamp,
                log_type=log_type,
                action_label=action_label,
                message=message,
                raw_text=text,
                filename=_display_name(source),
                source_path=source,
                destination_path=destination,
            )

        if match := _SUCCESS_RE.match(text):
            source = match.group("source").strip()
            destination = match.group("destination").strip()
            return cls(
                timestamp=current_timestamp,
                log_type="success",
                action_label="SUCCESS",
                message=_format_transition("Moved", source, destination, emphasized=True),
                raw_text=text,
                filename=_display_name(source),
                source_path=source,
                destination_path=destination,
            )

        if match := _FAILED_RE.match(text):
            source = match.group("source").strip()
            destination = match.group("destination").strip()
            reason = (match.group("reason") or "").strip()
            message = _format_transition("Failed", source, destination, emphasized=True)
            if reason:
                message = f"{message}. Reason: {reason}"
            return cls(
                timestamp=current_timestamp,
                log_type="error",
                action_label="ERROR",
                message=message,
                raw_text=text,
                filename=_display_name(source),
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

        if match := _UNDO_RESULT_RE.match(text):
            status = (match.group("status") or "").strip().lower()
            action_description = (match.group("action") or "").strip()
            return cls(
                timestamp=current_timestamp,
                log_type="undo" if status == "success" else "error",
                action_label="UNDO" if status == "success" else "ERROR",
                message=text,
                raw_text=text,
                filename=_display_name(action_description),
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

        if action_type in {"move", "copy"}:
            verb = "Moved" if action_type == "move" else "Copied"
            message = _format_transition(verb, source_path, destination_path, emphasized=True)
        elif action_type == "delete":
            message = f"Deleted {_bold(filename)}"
        else:
            message = f"{action_type.upper().title()}: {filename}"

        action_label = "SUCCESS" if status == "success" else ("ERROR" if status == "error" else action_type.upper())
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

    # Accept LogEntry-like objects coming from a different import path
    # (for example src.core.log_events.LogEntry vs core.log_events.LogEntry).
    if all(hasattr(entry, attr) for attr in ("timestamp", "log_type", "action_label", "message")):
        return LogEntry(
            timestamp=_coerce_timestamp(getattr(entry, "timestamp", None)),
            log_type=_normalize_log_type(str(getattr(entry, "log_type", "info"))),
            action_label=str(getattr(entry, "action_label", "INFO") or "INFO"),
            message=str(getattr(entry, "message", "") or ""),
            raw_text=str(getattr(entry, "raw_text", "") or ""),
            filename=str(getattr(entry, "filename", "") or ""),
            source_path=str(getattr(entry, "source_path", "") or ""),
            destination_path=str(getattr(entry, "destination_path", "") or ""),
            action_id=str(getattr(entry, "action_id", "") or ""),
            undoable=bool(getattr(entry, "undoable", False)),
        )

    if isinstance(entry, Mapping):
        if "message" in entry:
            return LogEntry.from_text(str(entry.get("message", "")))
        return LogEntry.from_history_record(entry)

    return LogEntry.from_text(str(entry))
