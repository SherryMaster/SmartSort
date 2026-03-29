import os
import shutil
import logging
from pathlib import Path
from typing import Tuple, Optional
from datetime import datetime

try:
    from src.utils.exception_handler import ErrorRecovery, FileOperationError
except ModuleNotFoundError:
    from utils.exception_handler import ErrorRecovery, FileOperationError

logger = logging.getLogger(__name__)

class FileServiceException(Exception):
    """Base exception for file service errors."""
    pass

class FileService:
    def __init__(self, max_retries: int = 3) -> None:
        self.max_retries = max_retries

    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists at the given path."""
        try:
            return Path(file_path).is_file()
        except Exception as e:
            logger.error(f"Error checking file existence: {e}")
            return False

    def directory_exists(self, dir_path: str) -> bool:
        """Check if a directory exists at the given path."""
        try:
            return Path(dir_path).is_dir()
        except Exception as e:
            logger.error(f"Error checking directory existence: {e}")
            return False
    
    def create_directory(self, dir_path: str) -> bool:
        """Create a directory if it does not exist."""
        try:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Directory created or already exists: {dir_path}")
            return True
        except Exception as e:
            logger.error(f"Error creating directory: {e}")
            return False
    
    def get_file_extension(self, file_path: str) -> Optional[str]:
        """Get the file extension from a file path."""
        try:
            return Path(file_path).suffix.lower().strip('.')
        except Exception as e:
            logger.error(f"Error getting file extension: {e}")
            return None
    
    def is_file_locked(self, file_path: str) -> bool:
        """Check if a file is locked by trying to open it."""
        if not self.file_exists(file_path):
            return False
        try:
            if os.name == 'nt':  # Windows
                with open(file_path, 'r+'):
                    pass
            return False
        except (OSError, IOError):
            return True
    
    def move_file(self, source: str, destination: str, rename_on_collision: bool = True) -> Tuple[bool, str]:
        """Move a file from source to destination, with optional renaming on collision."""
        try:
            
            # Import safety checks
            try:
                from src.utils.safety_checks import SafetyChecks
            except ModuleNotFoundError:
                from utils.safety_checks import SafetyChecks

            # Check file safety
            safe, warning = SafetyChecks.check_file_safety(source)
            if not safe:
                return False, warning

            # Check destination safety
            dest_dir = Path(destination).parent
            safe, warning = SafetyChecks.check_destination_safety(str(dest_dir))
            if not safe:
                return False, warning

            # Check disk space
            enough_space, message = SafetyChecks.check_disk_space(str(dest_dir))
            if not enough_space:
                return False, message
            
            if not self.file_exists(source):
                msg = f"Source file does not exist: {source}"
                logger.error(msg)
                return False, msg
            if self.is_file_locked(source):
                msg = f"Source file is locked: {source}"
                logger.error(msg)
                return False, msg
            
            dest_path = Path(destination)
            if dest_path.exists():
                if rename_on_collision:
                    dest_path = self._rename_file_on_collision(dest_path)
                    if dest_path is None:
                        msg = f"Failed to resolve file collision for: {destination}"
                        logger.error(msg)
                        return False, msg
            
            dest_path.parent.mkdir(parents=True, exist_ok=True)

            def _move_operation() -> None:
                shutil.move(source, dest_path)

            ErrorRecovery.retry_operation(
                _move_operation,
                max_retries=self.max_retries,
                delay=0.25,
            )
            logger.info(f"File moved from {source} to {dest_path}")
            return True, f"File moved to {dest_path}"
            
        except Exception as e:
            file_error = FileOperationError(
                f"Error moving file from {source} to {destination}: {e}"
            )
            msg = str(file_error)
            logger.error(msg)
            return False, msg
    
    def _rename_file_on_collision(self, file_path: Path) -> Optional[Path]:
        """Generate a new file name if there is a collision."""
        try:
            stem = file_path.stem
            suffix = file_path.suffix
            parent = file_path.parent

            counter = 1
            while counter <= 100:
                new_name = f"{stem}_{counter}{suffix}"
                new_path = parent / new_name
                if not new_path.exists():
                    return new_path
                counter += 1

            return None
        except Exception as e:
            logger.error(f"Error handling collision: {e}")
            return None