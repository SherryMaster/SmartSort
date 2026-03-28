"""
Sorting Service - Coordinates file sorting operations.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple, Callable

from src.core.file_service import FileService
from src.core.rule_engine import RuleEngine
from src.utils.history_manager import HistoryManager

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
                logger.debug(f"Discovering file: {entry.name}")
                
                category = self.rule_engine.categorize_file(entry.name)
                if category is None:
                    logger.debug(f"No category rule matched: {entry.name}")
                    continue
                
                logger.debug(f"Category matched: {entry.name} -> {category}")
                
                category_dir = dir_path / category
                dir_created = self.file_service.create_directory(str(category_dir))   
                if not dir_created:
                    logger.error(f"Failed to create category directory: {category_dir}")
                    failed_files += 1
                    continue
                
                destination_path = str(category_dir / entry.name)
                move_ok, move_msg = self.file_service.move_file(str(entry), destination_path)

                if move_ok:
                    sorted_files += 1
                    logger.info(f"Moved file: {entry.name} -> {category}")
                    self._safe_log_move_history(str(entry), destination_path)
                    self._safe_emit_progress(f"SUCCESS: {entry.name} -> {category}")
                else:
                    failed_files += 1
                    logger.error(f"Failed to move file: {entry.name} -> {category}. Reason: {move_msg}")
                    self._safe_emit_progress(f"FAILED: {entry.name} -> {category}. Reason: {move_msg}")
                    
            return total_files, sorted_files, failed_files
        
        except Exception as e:
            logger.error(f"Error during sorting: {e}")
            return (0, 0, 0)
    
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