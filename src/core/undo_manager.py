"""
Undo Manager - Handles undo operations and rollback logic.
"""

import logging
import shutil
from pathlib import Path
from typing import Optional, List, Union

try:
    from src.core.log_events import LogEntry, format_action_description, format_undo_result_message
    from src.utils.history_manager import Action, HistoryManager
    from src.core.file_service import FileService
except ModuleNotFoundError:
    from core.log_events import LogEntry, format_action_description, format_undo_result_message
    from utils.history_manager import Action, HistoryManager
    from core.file_service import FileService


logger = logging.getLogger(__name__)

class UndoManager:
    """Manages undo operations."""
    
    def __init__(self, history_manager: HistoryManager, file_service: FileService):
        """Store dependencies used by undo operations."""
        self.history = history_manager
        self.file_service = file_service
    
    def undo_action(self, action_or_id: Union[Action, str]) -> tuple[bool, str]:
        """
        Undo a specific history action selected by id or record.

        The action remains in history unless the reversal succeeds.
        """
        action = self._resolve_action(action_or_id)
        if action is None:
            return False, format_undo_result_message(False, "No matching action")

        action_description = format_action_description(
            action.action_type,
            action.source_path,
            action.destination_path,
        )

        if not self.history.is_action_undoable(action):
            return False, f"{format_undo_result_message(False, action_description)}. Reason: action is not undoable"

        try:
            if action.action_type == "move": 
                success, reason = self._undo_move(action)
            elif action.action_type == "copy":
                success, reason = self._undo_copy(action)
            elif action.action_type == "delete":
                success, reason = self._undo_delete(action)
            else:
                return False, f"{format_undo_result_message(False, action_description)}. Reason: unknown action type"

            if success and not self.history.remove_action_by_id(action.id):
                logger.warning(f"Undo succeeded but failed to remove action from history: {action.id}")

            if success:
                return True, format_undo_result_message(True, action_description)

            return False, f"{format_undo_result_message(False, action_description)}. Reason: {reason}"
        except Exception as e:
            logger.error(f"Error undoing action: {e}")
            return False, f"{format_undo_result_message(False, action_description)}. Reason: {e}"

    def undo_last_action(self) -> tuple[bool, str]:
        """Undo the most recent action in history."""
        if not self.history.history:
            return False, "No actions to undo"

        return self.undo_action(self.history.history[-1])

    def _undo_move(self, action: Action) -> tuple[bool, str]:
        """
        Undo a move operation by restoring a file to its original source path.
        
        Args:
            action (Action): An Action object containing the source_path and destination_path
                            of the move operation to be undone.
        Returns:
            tuple[bool, str]: A tuple containing:
                - bool: True if the undo operation was successful, False otherwise.
                - str: A descriptive message indicating the result of the operation.
        Raises:
            No explicit exceptions are raised; all exceptions are caught and returned
            as a failure status with an error message.
        Notes:
            - If the destination file does not exist, returns False.
            - If the source path already exists, returns False (cannot overwrite).
            - Creates parent directories of the source path if they don't exist.
            - Logs successful operations to the logger.
        """
        
        try:
            dest_path = Path(action.destination_path)
            source_path = Path(action.source_path)
            
            if not dest_path.exists():
                return False, f"File not found at: {action.destination_path}"
            
            source_path.parent.mkdir(parents=True, exist_ok=True)

            if source_path.exists():
                return False, f"Cannot restore: file already exists at: {action.source_path}"

            
            shutil.move(str(dest_path), str(source_path))
            logger.info("Undo move succeeded: %s -> %s", dest_path, source_path)
            return True, "OK"
        except Exception as e:
            return False, f"Failed to undo move: {e}"
    
    def _undo_copy(self, action: Action) -> tuple[bool, str]:
        """Undo a copy operation."""
        try:
            dest_path = Path(action.destination_path)

            if not dest_path.exists():
                return False, f"File not found: {action.destination_path}"

            dest_path.unlink()
            logger.info("Undo copy succeeded by deleting: %s", dest_path)
            return True, "OK"
        except Exception as e:
            return False, f"Failed to undo copy: {e}"
    
    def _undo_delete(self, action: Action) -> tuple[bool, str]:
        """Undo a delete operation."""
        try:
            # Check if backup exists
            backup_path = Path(f"{action.source_path}.backup")
            if not backup_path.exists():
                return False, f"Backup not found: {backup_path}"

            source_path = Path(action.source_path)
            source_path.parent.mkdir(parents=True, exist_ok=True)

            # Restore from backup
            shutil.copy2(str(backup_path), str(source_path))
            backup_path.unlink()

            logger.info("Undo delete succeeded by restoring: %s", source_path)
            return True, "OK"
        except Exception as e:
            return False, f"Failed to undo delete: {e}"
    
    def get_last_action_description(self) -> Optional[str]:
        """
        Get a human-readable description of the last action without executing undo.
        
        This is used to display a confirmation dialog before the user confirms the undo.
        
        Returns:
            Optional[str]: A description like "Moved 'file.txt' to 'Documents/'" 
                          or None if no actions exist in history.
        """
        if not self.history.history:
            return None

        action = self.history.history[-1]
        return self.get_action_description(action)

    def get_action_description(self, action_or_id: Union[Action, str]) -> Optional[str]:
        """Get a human-readable description for a selected action."""
        action = self._resolve_action(action_or_id)
        if action is None:
            return None

        return format_action_description(action.action_type, action.source_path, action.destination_path)

    def _resolve_action(self, action_or_id: Union[Action, str]) -> Optional[Action]:
        if isinstance(action_or_id, Action):
            return action_or_id

        action_id = str(action_or_id).strip()
        if not action_id:
            return None

        return self.history.get_action_by_id(action_id)
    
    def get_undo_history(self, limit: int = 20) -> List[LogEntry]:
        """
        Retrieve the undo history with an optional limit.
        
        Args:
            limit (int, optional): Maximum number of history entries to retrieve. 
                                  Defaults to 20.
        Returns:
            List[LogEntry]: Structured history entries in chronological order.
        Example:
            >>> history = manager.get_undo_history(limit=10)
            >>> print(history[0])
            '2024-01-15 10:30:45: MOVE - document.txt'
        """
        
        history = self.history.get_history(limit)
        return [LogEntry.from_history_record(h) for h in history]
    