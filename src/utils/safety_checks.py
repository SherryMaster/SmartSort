"""
Safety Checks - Pre-operation validation and safety guardrails.
"""

import logging
from pathlib import Path
from typing import Tuple

logger = logging.getLogger(__name__)

class SafetyChecks:
    """Performs safety checks before file operations."""

    RESTRICTED_EXTENSIONS = {
        'exe', 'dll', 'sys', 'bat', 'cmd', 'com', 'msi',
        'sh', 'bash', 'py', 'pyw', 'vbs', 'js'
    }

    RESTRICTED_FOLDERS = {
        'system32', 'syswow64', 'windows', 'winnt',
        'boot', 'system', 'library', 'opt', 'proc', 'sys'
    }

    @staticmethod
    def check_file_safety(file_path: str) -> Tuple[bool, str]:
        """
        Check if file is safe to move.

        Returns:
            Tuple (safe: bool, warning: str)
        """
        try:
            path = Path(file_path)

            # Check if hidden
            if path.name.startswith('.'):
                return False, "Hidden files skipped"

            # Check extension
            ext = path.suffix.lower().lstrip('.')
            if ext in SafetyChecks.RESTRICTED_EXTENSIONS:
                return False, "Restricted file type"

            # Check size (optional limit)
            max_size_gb = 5
            max_size_bytes = max_size_gb * 1024 * 1024 * 1024
            if path.stat().st_size > max_size_bytes:
                return False, f"File too large (>{max_size_gb}GB)"

            return True, ""
        except Exception as e:
            return False, f"Safety check failed: {e}"

    @staticmethod
    def check_destination_safety(folder_path: str) -> Tuple[bool, str]:
        """Check if destination folder is safe."""
        try:
            path = Path(folder_path)

            # Check if system folder
            folder_name = path.name.lower()
            if folder_name in SafetyChecks.RESTRICTED_FOLDERS:
                return False, "System folder - operation blocked"

            # Check if path is in restricted locations
            restricted_roots = ['C:\\Windows', 'C:\\Program Files', '/etc', '/sys']
            for root in restricted_roots:
                if str(path).startswith(root):
                    return False, "Location is protected"

            return True, ""
        except Exception as e:
            return False, f"Destination check failed: {e}"

    @staticmethod
    def check_disk_space(directory: str,
                        required_mb: int = 100) -> Tuple[bool, str]:
        """
        Check available disk space.

        Returns:
            Tuple (enough_space: bool, message: str)
        """
        try:
            import shutil
            stat = shutil.disk_usage(directory)
            available_mb = stat.free / (1024 * 1024)

            if available_mb < required_mb:
                return False, f"Insufficient disk space: {available_mb:.1f}MB free"

            return True, f"Available: {available_mb:.1f}MB"
        except Exception as e:
            return False, f"Disk check failed: {e}"