"""
Sorting Service - Coordinates file sorting operations.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple, Callable

try:
    from src.core.file_service import FileService
    from src.core.log_events import LogEntry
    from src.core.rule_engine import RuleEngine
    from src.utils.history_manager import HistoryManager
    from src.utils.safety_checks import SafetyChecks
    from src.utils.validators import Validators
except ModuleNotFoundError:
    from core.file_service import FileService
    from core.log_events import LogEntry
    from core.rule_engine import RuleEngine
    from utils.history_manager import HistoryManager
    from utils.safety_checks import SafetyChecks
    from utils.validators import Validators

logger = logging.getLogger(__name__)

class SortingService:
    """Orchestrates file sorting workflow."""
    
    def __init__(
        self,
        rule_engine: RuleEngine,
        file_service: FileService,
        history_manager: HistoryManager,
    ) -> None:
        self.rule_engine = rule_engine
        self.file_service = file_service
        self.history = history_manager
        self.on_progress: Optional[Callable[[object], None]] = None
    
    def sort_directory(self, directory: str) -> Tuple[int, int, int]:
        """
        Sort files in a directory.
        
        Returns:
            Tuple of (total_files, sorted_files, failed_files)
        """
        
        try:
            valid, message = Validators.validate_directory_path(directory)
            if not valid:
                logger.error(f"Invalid sort directory: {message}")
                self._safe_emit_progress(f"FAILED: invalid directory ({message})")
                return (0, 0, 0)

            safe, warning = SafetyChecks.check_destination_safety(directory)
            if not safe:
                logger.error(f"Blocked sort for unsafe directory '{directory}': {warning}")
                self._safe_emit_progress(f"FAILED: unsafe directory ({warning})")
                return (0, 0, 0)

            dir_path = Path(directory)

            files = sorted(
                (entry for entry in dir_path.iterdir() if entry.is_file()),
                key=lambda path: path.name.lower(),
            )

            total_files = 0
            sorted_files = 0
            failed_files = 0
            skipped_files = 0

            total_files = len(files)
            self._safe_emit_progress(f"Detected {total_files} files to sort.")

            directory_counts: dict[str, int] = {}

            for index, entry in enumerate(files, start=1):
                sorted_ok, failed_ok, category = self.sort_file(
                    str(entry),
                    directory,
                    progress_index=index,
                )
                if sorted_ok:
                    sorted_files += 1
                    if category:
                        directory_counts[category] = directory_counts.get(category, 0) + 1
                elif failed_ok:
                    failed_files += 1
                else:
                    skipped_files += 1

            self._safe_emit_progress(self._format_sort_summary(directory_counts, failed_files, skipped_files))
            return total_files, sorted_files, failed_files
        
        except Exception as e:
            logger.error(f"Error during sorting: {e}")
            return (0, 0, 0)

    def sort_file(
        self,
        file_path: str,
        base_directory: Optional[str] = None,
        progress_index: Optional[int] = None,
    ) -> Tuple[bool, bool, Optional[str]]:
        """
        Sort a single file.

        Returns:
            Tuple[bool, bool]: (sorted_successfully, failed_to_sort)
        """
        try:
            source = Path(file_path)
            if not source.exists() or not source.is_file():
                logger.debug(f"Skipping non-file path: {file_path}")
                self._safe_emit_progress(
                    self._format_move_progress(
                        "Skipped",
                        source.name or str(source),
                        "not a file",
                        progress_index,
                    )
                )
                return False, False, None

            file_valid, file_error = Validators.validate_file_path(file_path)
            if not file_valid:
                logger.error(f"Invalid file path '{file_path}': {file_error}")
                self._safe_emit_progress(
                    self._format_move_progress(
                        "Failed",
                        source.name or str(source),
                        "validation",
                        progress_index,
                        reason=file_error,
                    )
                )
                return False, True, None

            target_root = Path(base_directory) if base_directory else source.parent

            target_valid, target_error = Validators.validate_directory_path(str(target_root))
            if not target_valid:
                logger.error(f"Invalid target root '{target_root}': {target_error}")
                self._safe_emit_progress(
                    self._format_move_progress(
                        "Failed",
                        source.name,
                        "target directory",
                        progress_index,
                        reason=target_error,
                    )
                )
                return False, True, None

            safe, warning = SafetyChecks.check_destination_safety(str(target_root))
            if not safe:
                logger.error(f"Blocked unsafe target root '{target_root}': {warning}")
                self._safe_emit_progress(
                    self._format_move_progress(
                        "Failed",
                        source.name,
                        "target directory",
                        progress_index,
                        reason=warning,
                    )
                )
                return False, True, None

            category_names = set(self.rule_engine.get_all_categories())
            try:
                relative_parts = source.relative_to(target_root).parts
            except ValueError:
                relative_parts = source.parts

            if any(part in category_names for part in relative_parts[:-1]) or source.parent.name in category_names:
                self._safe_emit_progress(
                    self._format_move_progress(
                        "Skipped",
                        source.name,
                        source.parent.name or "categorized folder",
                        progress_index,
                        reason="already in category folder",
                    )
                )
                return False, False, None

            category = self.rule_engine.categorize_file(source.name)
            if category is None:
                logger.debug(f"No category rule matched: {source.name}")
                self._safe_emit_progress(
                    self._format_move_progress(
                        "Skipped",
                        source.name,
                        "no matching rule",
                        progress_index,
                    )
                )
                return False, False, None

            category_dir = target_root / category
            if not self.file_service.create_directory(str(category_dir)):
                logger.error(f"Failed to create category directory: {category_dir}")
                self._safe_emit_progress(self._format_move_progress("Failed", source.name, category, progress_index))
                return False, True, category

            destination_path = str(category_dir / source.name)
            move_ok, move_msg = self.file_service.move_file(str(source), destination_path)
            if move_ok:
                logger.info(f"Moved file: {source.name} -> {category}")
                self._safe_log_move_history(str(source), destination_path)
                self._safe_emit_progress(self._format_move_progress("Moved", source.name, category, progress_index))
                return True, False, category

            logger.error(f"Failed to move file: {source.name} -> {category}. Reason: {move_msg}")
            self._safe_emit_progress(
                self._format_move_progress(
                    "Failed",
                    source.name,
                    category,
                    progress_index,
                    reason=move_msg,
                )
            )
            return False, True, category
        except Exception as e:
            logger.error(f"Error sorting file '{file_path}': {e}")
            self._safe_emit_progress(
                self._format_move_progress(
                    "Failed",
                    Path(file_path).name or file_path,
                    "processing",
                    progress_index,
                    reason=str(e),
                )
            )
            return False, True, None
    
    def _safe_log_move_history(self, source_path: str, destination_path: str) -> None:
        """Log move history without breaking the sorting flow."""
        try:
            self.history.log_file_move(source_path, destination_path, "success")
        except Exception as exc:
            logger.error(f"History logging failed for {source_path}: {exc}")


    def _safe_emit_progress(self, message: str) -> None:
        """Emit progress callback safely if callback is configured."""
        if not self.on_progress:
            return
        try:
            self.on_progress(LogEntry.from_text(message))
        except Exception as exc:
            logger.error(f"Progress callback failed: {exc}")

    def _format_move_progress(
        self,
        action: str,
        filename: str,
        category: str,
        progress_index: Optional[int],
        reason: Optional[str] = None,
    ) -> str:
        prefix = f"{progress_index}) " if progress_index is not None else ""
        message = f"{prefix}{action} {filename} -> {category}"
        if reason:
            message = f"{message}. Reason: {reason}"
        return message

    def _format_sort_summary(self, directory_counts: dict[str, int], failed_files: int, skipped_files: int) -> str:
        lines = ["Sorting Summary:"]
        for directory, count in directory_counts.items():
            lines.append(f"{count} files added in {directory}")

        if failed_files:
            lines.append(f"{failed_files} files failed to get sorted")

        if skipped_files:
            lines.append(f"{skipped_files} files skipped")

        return "\n".join(lines)
