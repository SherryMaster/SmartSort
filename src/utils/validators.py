"""
Validators - Input validation and safety checks.
"""

import logging
import os
import re
from pathlib import Path
from typing import Tuple, Any, Dict, List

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
    def normalize_extension(extension: str) -> str:
        """Normalize extension input by trimming, removing leading dot, and lowering case."""
        return extension.strip().lstrip('.').lower()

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

        custom_rules = config.get("custom_rules", [])
        valid_rules, rule_message, _ = Validators.validate_custom_rules(custom_rules)
        if not valid_rules:
            return False, f"Invalid custom_rules: {rule_message}"

        return True, ""

    @staticmethod
    def validate_custom_rule_entry(rule: Dict[str, Any]) -> Tuple[bool, str, Dict[str, str]]:
        """
        Validate one custom sorting rule.

        Expected fields:
            - filename_contains: str (optional)
            - extension: str (optional, with or without leading dot)
            - target_directory: str (required)
        """
        if not isinstance(rule, dict):
            return False, "Rule must be an object", {}

        filename_contains = str(rule.get("filename_contains", "")).strip()
        raw_extension = str(rule.get("extension", "")).strip()
        target_directory = str(rule.get("target_directory", "")).strip()

        if not filename_contains and not raw_extension:
            return False, "At least one of filename or extension is required", {}

        normalized_extension = ""
        if raw_extension:
            normalized_extension = Validators.normalize_extension(raw_extension)
            valid_extension, extension_error = Validators.validate_extension(normalized_extension)
            if not valid_extension:
                return False, extension_error, {}

        valid_target, target_error = Validators.validate_category_name(target_directory)
        if not valid_target:
            return False, f"Invalid target directory: {target_error}", {}

        normalized_rule = {
            "filename_contains": filename_contains,
            "extension": normalized_extension,
            "target_directory": target_directory,
        }
        return True, "", normalized_rule

    @staticmethod
    def validate_custom_rules(rules: Any) -> Tuple[bool, str, List[Dict[str, str]]]:
        """Validate and normalize full custom rules list."""
        if rules is None:
            return True, "", []

        if not isinstance(rules, list):
            return False, "custom_rules must be a list", []

        normalized_rules: List[Dict[str, str]] = []
        seen = set()

        for index, rule in enumerate(rules):
            valid, message, normalized = Validators.validate_custom_rule_entry(rule)
            if not valid:
                return False, f"Rule {index + 1}: {message}", []

            duplicate_key = (
                normalized["filename_contains"],
                normalized["extension"],
                normalized["target_directory"].lower(),
            )
            if duplicate_key in seen:
                return False, f"Rule {index + 1}: duplicate rule", []

            seen.add(duplicate_key)
            normalized_rules.append(normalized)

        return True, "", normalized_rules