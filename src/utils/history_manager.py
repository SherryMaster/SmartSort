"""
History Manager - Action tracking and undo functionality.
"""

import json
import logging
import uuid
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def _default_history_path() -> Path:
    import sys

    if getattr(sys, "frozen", False):
        from .constants import user_data_dir

        return user_data_dir() / "history.json"
    return Path(__file__).parent.parent / "history.json"


class Action:
    """Represents a file operation action."""
    
    def __init__(self, action_type: str, source_path: str, destination_path: str, status: str = "success") -> None:
        """Initialize an action."""
        
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.now().isoformat()
        self.action_type = action_type
        self.source_path = source_path
        self.destination_path = destination_path
        self.status = status
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the action to a dictionary."""
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "action_type": self.action_type,
            "source_path": self.source_path,
            "destination_path": self.destination_path,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Action':
        """Create an Action instance from a dictionary."""
        action = cls(
            data.get("action_type", "move"),
            data.get("source_path", ""),
            data.get("destination_path", ""),
            data.get("status", "success")
        )
        action.id = data.get("id", action.id)
        action.timestamp = data.get("timestamp", action.timestamp)
        return action

class HistoryManager:
    """Manages the history of file operations for undo functionality."""
    
    MAX_RECORDS = 100
    UNDOABLE_ACTION_TYPES = {"move", "copy", "delete"}
    
    def __init__(self, history_path: Optional[str] = None) -> None:
        if history_path is None:
            self.history_path = _default_history_path()
        else:
            self.history_path = Path(history_path)
        
        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history: List[Action] = self._load_history()
    
    def _load_history(self) -> List[Action]:
        """Load history from the JSON file."""
        try:
            if self.history_path.exists():
                with self.history_path.open('r') as f:
                    data = json.load(f)
                history = [Action.from_dict(item) for item in data]
                logger.info(f"History loaded: {len(history)} records")
                return history
        except Exception as e:
            logger.error(f"Error loading history: {e}")
        return []
    
    def add_action(self, action: Action) -> bool:
        try:
            self.history.append(action)
            if len(self.history) > self.MAX_RECORDS:
                self.history = self.history[-self.MAX_RECORDS:]
            
            self._save_history()
            logger.info(f"Action added to history: {action.to_dict()}")
            return True
        except Exception as e:
            logger.error(f"Error adding action to history: {e}")
            return False
    
    def log_file_move(self, source_path: str, destination_path: str, status: Optional[str]) -> bool:
        """Log a file move action to history."""
        action = Action(action_type="move", source_path=source_path, destination_path=destination_path, status=status or "unknown")
        return self.add_action(action)

    def get_action_by_id(self, action_id: str) -> Optional[Action]:
        """Return a history action by its stable id."""
        for action in self.history:
            if action.id == action_id:
                return action
        return None

    def is_action_undoable(self, action: Action) -> bool:
        """Return True when an action can be reversed safely."""
        return action.action_type in self.UNDOABLE_ACTION_TYPES and action.status == "success"

    def remove_action_by_id(self, action_id: str) -> bool:
        """Remove a single action from history using its id."""
        for index, action in enumerate(self.history):
            if action.id != action_id:
                continue

            del self.history[index]
            if self._save_history():
                return True

            self.history.insert(index, action)
            return False
        return False
    
    def undo_last_action(self) -> Optional[Action]:
        """Undo the last action and return it."""
        try:
            if not self.history:
                logger.warning("No actions to undo")
                return None
            else:
                last_action = self.history.pop()
                self._save_history()
                logger.info(f"Last action undone: {last_action.action_type}")
                return last_action
        except Exception as e:
            logger.error(f"Error undoing last action: {e}")
            return None
    
    def get_history(self, limit: int = 50) -> list[Dict]:
        """Get a list of recent actions in history."""
        return [action.to_dict() for action in self.history[-limit:]]
    
    def _save_history(self) -> bool:
        """Save the current history to the JSON file."""
        try:
            action_list = [action.to_dict() for action in self.history]
            with self.history_path.open('w') as f:
                json.dump(action_list, f, indent=4)
            logger.info(f"History saved: {len(self.history)} records")
            return True
        except Exception as e:
            logger.error(f"Error saving history: {e}")
            return False