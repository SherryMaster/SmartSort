"""
Validators - Input validation and safety checks.
"""

import logging
import os
import re
from pathlib import Path
from typing import Tuple

logger = logging.getLogger(__name__)

class Validators:
    """Input and state validation checks."""

    @staticmethod
    def validate_directory_path(path: str) -> Tuple[bool, str]:
        """
        Validate directory path.

        Returns:
            Tuple (is_valid: bool, error_message: str)
        """
        if not path:
            return False, "Directory path cannot be empty"

        try:
            dir_path = Path(path)
            if not dir_path.exists():
                return False, f"Directory does not exist: {path}"

            if not dir_path.is_dir():
                return False, f"Path is not a directory: {path}"

            # Check read permissions
            if not os.access(path, os.R_OK):
                return False, "Directory is not readable"

            return True, ""
        except Exception as e:
            return False, f"Invalid directory path: {e}"

    @staticmethod
    def validate_file_path(path: str) -> Tuple[bool, str]:
        """Validate file path."""
        if not path:
            return False, "File path cannot be empty"

        try:
            file_path = Path(path)
            if not file_path.parent.exists():
                return False, "Parent directory does not exist"

            return True, ""
        except Exception as e:
            return False, f"Invalid file path: {e}"

    @staticmethod
    def validate_extension(extension: str) -> Tuple[bool, str]:
        """Validate file extension format."""
        if not extension:
            return False, "Extension cannot be empty"

        ext = extension.lstrip('.')
        if not re.match(r'^[a-zA-Z0-9]{1,10}$', ext):
            return False, "Invalid extension format"

        return True, ""

    @staticmethod
    def validate_category_name(name: str) -> Tuple[bool, str]:
        """Validate category folder name."""
        if not name or len(name) > 100:
            return False, "Category name must be 1-100 characters"

        invalid_chars = r'[<>:"\|?*\x00-\x1f]'
        if re.search(invalid_chars, name):
            return False, "Category name contains invalid characters"

        return True, ""

    @staticmethod
    def validate_config_structure(config: dict) -> Tuple[bool, str]:
        """Validate configuration file structure."""
        required_keys = ["monitoring", "categories"]

        for key in required_keys:
            if key not in config:
                return False, f"Missing required key: {key}"

        return True, ""