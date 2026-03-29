"""
Sorting Service - Coordinates file sorting operations.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple, Callable

try:
    from src.core.file_service import FileService
    from src.core.rule_engine import RuleEngine
    from src.utils.history_manager import HistoryManager
except ModuleNotFoundError:
    from core.file_service import FileService
    from core.rule_engine import RuleEngine
    from utils.history_manager import HistoryManager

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
        self.on_progress: Optional[Callable[[str], None]] = None
    
    def sort_directory(self, directory: str) -> Tuple[int, int, int]:
        """
        Sort files in a directory.
        
        Returns:
            Tuple of (total_files, sorted_files, failed_files)
        """
        
        try:
            dir_path = Path(directory)
            
            # Input validation
            if not dir_path.exists() or not dir_path.is_dir():
                logger.error(f"Directory does not exist: {directory}")
                return (0, 0, 0)
            
            total_files = 0
            sorted_files = 0
            failed_files = 0
            
            for entry in dir_path.iterdir():
                if not entry.is_file():
                    continue

                total_files += 1
                sorted_ok, failed_ok = self.sort_file(str(entry), directory)
                if sorted_ok:
                    sorted_files += 1
                elif failed_ok:
                    failed_files += 1
                    
            return total_files, sorted_files, failed_files
        
        except Exception as e:
            logger.error(f"Error during sorting: {e}")
            return (0, 0, 0)

    def sort_file(self, file_path: str, base_directory: Optional[str] = None) -> Tuple[bool, bool]:
        """
        Sort a single file.

        Returns:
            Tuple[bool, bool]: (sorted_successfully, failed_to_sort)
        """
        try:
            source = Path(file_path)
            if not source.exists() or not source.is_file():
                logger.debug(f"Skipping non-file path: {file_path}")
                return False, False

            target_root = Path(base_directory) if base_directory else source.parent

            # Skip files already inside a known category folder.
            if source.parent.name in self.rule_engine.get_all_categories():
                return False, False

            category = self.rule_engine.categorize_file(source.name)
            if category is None:
                logger.debug(f"No category rule matched: {source.name}")
                return False, False

            category_dir = target_root / category
            if not self.file_service.create_directory(str(category_dir)):
                logger.error(f"Failed to create category directory: {category_dir}")
                self._safe_emit_progress(
                    f"FAILED: {source.name} -> {category}. Reason: could not create target directory"
                )
                return False, True

            destination_path = str(category_dir / source.name)
            move_ok, move_msg = self.file_service.move_file(str(source), destination_path)
            if move_ok:
                logger.info(f"Moved file: {source.name} -> {category}")
                self._safe_log_move_history(str(source), destination_path)
                self._safe_emit_progress(f"SUCCESS: {source.name} -> {category}")
                return True, False

            logger.error(f"Failed to move file: {source.name} -> {category}. Reason: {move_msg}")
            self._safe_emit_progress(f"FAILED: {source.name} -> {category}. Reason: {move_msg}")
            return False, True
        except Exception as e:
            logger.error(f"Error sorting file '{file_path}': {e}")
            return False, True
    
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
            self.on_progress(message)
        except Exception as exc:
            logger.error(f"Progress callback failed: {exc}")