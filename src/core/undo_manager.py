"""
Undo Manager - Handles undo operations and rollback logic.
"""

import logging
import shutil
from pathlib import Path
from typing import Optional, List

try:
    from src.utils.history_manager import Action, HistoryManager
    from src.core.file_service import FileService
except ModuleNotFoundError:
    from utils.history_manager import Action, HistoryManager
    from core.file_service import FileService


logger = logging.getLogger(__name__)

class UndoManager:
    """Manages undo operations."""
    
    def __init__(self, history_manager: HistoryManager, file_service: FileService):
        """Store dependencies used by undo operations."""
        self.history = history_manager
        self.file_service = file_service
    
    def undo_last_action(self) -> tuple[bool, str]:
        """
        Undo the last action performed in the history.
        Retrieves the most recent action from the history and reverses its effects
        based on the action type. Supported action types include 'move', 'copy',
        and 'delete'.
        
        Returns:
            tuple[bool, str]: A tuple containing:
                - bool: True if the undo operation was successful, False otherwise
                - str: A message describing the result of the operation. Returns
                       a success message on successful undo, or an error message
                       if the undo fails or no actions are available
        Raises:
            No exceptions are raised. Errors are caught and returned as part of
            the return tuple. If an undo operation fails, the action is re-added
            to the history.
        """
        
        
        action = self.history.undo_last_action()
        if action is None:
            return False, "No actions to undo"

        # Perform the undo operation based on action type
        try:
            if action.action_type == "move": 
                return self._undo_move(action)
            elif action.action_type == "copy":
                return self._undo_copy(action)
            elif action.action_type == "delete":
                return self._undo_delete(action)
            else:
                return False, f"Unknown action type: {action.action_type}"
        except Exception as e:
            logger.error(f"Error undoing action: {e}")
            # Re-add to history since undo failed
            self.history.add_action(action)
            return False, f"Undo failed: {e}"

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
            msg = f"✓ Undid move: restored {source_path.name} from {dest_path}"
            logger.info(msg)
            return True, msg
        except Exception as e:
            return False, f"Failed to undo move: {e}"
    
    def _undo_copy(self, action: Action) -> tuple[bool, str]:
        """Undo a copy operation."""
        try:
            dest_path = Path(action.destination_path)

            if not dest_path.exists():
                return False, f"File not found: {action.destination_path}"

            dest_path.unlink()
            msg = f"✓ Deleted copy: {dest_path.name}"
            logger.info(msg)
            return True, msg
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

            msg = f"✓ Restored: {source_path.name}"
            logger.info(msg)
            return True, msg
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
        source_name = Path(action.source_path).name
        dest_name = Path(action.destination_path).name
        
        if action.action_type == "move":
            return f"Moved '{source_name}' to '{dest_name}'"
        elif action.action_type == "copy":
            return f"Copied '{source_name}' to '{dest_name}'"
        elif action.action_type == "delete":
            return f"Deleted '{source_name}'"
        else:
            return f"{action.action_type.title()}: {source_name}"
    
    def get_undo_history(self, limit: int = 20) -> List[str]:
        """
        Retrieve the undo history with an optional limit.
        
        Args:
            limit (int, optional): Maximum number of history entries to retrieve. 
                                  Defaults to 20.
        Returns:
            List[str]: A list of formatted history entries, each containing the 
                       timestamp, action type, and source file name. Format is 
                       "TIMESTAMP: ACTION_TYPE - FILENAME".
        Example:
            >>> history = manager.get_undo_history(limit=10)
            >>> print(history[0])
            '2024-01-15 10:30:45: MOVE - document.txt'
        """
        
        history = self.history.get_history(limit)
        return [f"{h['timestamp']}: {h['action_type']} - {Path(h['source_path']).name}"
                for h in history]
    