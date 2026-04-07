"""
Configuration manager for SmartSort application.
This module provides functionality to load and manage configuration settings for the SmartSort application.
"""

import json
import logging
import shutil
from copy import deepcopy
from pathlib import Path
from typing import Dict, Optional, Any

try:
    from src.utils.exception_handler import ConfigurationError
    from src.utils.validators import Validators
except ModuleNotFoundError:
    from utils.exception_handler import ConfigurationError
    from utils.validators import Validators

logger = logging.getLogger(__name__)

def _default_config_path() -> Path:
    from .constants import user_data_dir

    return user_data_dir() / "config.json"


def _merge_dicts(defaults: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Deep-merge override values into defaults, preserving unknown keys."""
    merged = deepcopy(defaults)
    for key, value in override.items():
        if isinstance(merged.get(key), dict) and isinstance(value, dict):
            merged[key] = _merge_dicts(merged[key], value)
        else:
            merged[key] = value
    return merged


def get_default_config_template() -> Dict[str, Any]:
    """Return the full default SmartSort configuration template."""
    try:
        from .constants import bundled_path, PROJECT_ROOT

        template_candidates = [
            bundled_path("default_config.json"),
            PROJECT_ROOT / "packaging" / "default_config.json",
        ]

        for template_path in template_candidates:
            if not template_path.exists():
                continue

            with template_path.open("r", encoding="utf-8") as template_file:
                template_config = json.load(template_file)

            valid, message = Validators.validate_config_structure(template_config)
            if not valid:
                raise ConfigurationError(f"Default config template invalid: {message}")

            template_config["custom_rules"] = []
            return template_config
    except Exception as exc:
        logger.error(f"Failed to load packaged default config: {exc}")

    return {
        "version": "1.0.0",
        "application": {
            "name": "SmartSort",
            "auto_start": False,
            "minimize_to_tray": False,
            "run_on_startup": False,
        },
        "monitoring": {
            "enabled": False,
            "target_directory": "",
            "recursive": False,
            "debounce_timeout_seconds": 2,
        },
        "scheduling": {
            "enabled": False,
            "interval_minutes": 30,
            "run_at_times": ["09:00", "17:00"],
        },
        "categories": {
            "Images": ["jpg", "jpeg", "png", "gif", "bmp", "svg", "webp", "ico", "tiff"],
            "Documents": ["pdf", "docx", "xlsx", "pptx", "txt", "doc", "xls", "ppt", "odt"],
            "Videos": ["mp4", "avi", "mkv", "mov", "flv", "wmv", "webm", "m4v"],
            "Audio": ["mp3", "wav", "flac", "aac", "ogg", "wma", "m4a"],
            "Archives": ["zip", "rar", "7z", "tar", "gz", "bz2", "iso"],
            "Code": ["py", "js", "java", "cpp", "c", "php", "rb", "go", "rs"],
            "Executables": ["exe", "msi", "dmg", "app", "deb", "rpm"],
        },
        "custom_rules": [],
        "safety": {
            "create_backup_before_move": False,
            "confirm_before_move": False,
            "max_file_size_gb": 0,
            "skip_hidden_files": True,
            "skip_system_files": True,
        },
        "ui": {
            "theme": "light",
            "window_width": 900,
            "window_height": 600,
            "show_log_panel": True,
            "log_level": "INFO",
        },
    }


class ConfigManager:
    """Manages application configuration lifecycle."""
    def __init__(self, config_path: Optional[str] = None) -> None:
        """Initialize ConfigManager with optional config path."""
        if config_path is None:
            self.config_path = _default_config_path()
        else:
            self.config_path = Path(config_path)
        
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from the JSON file."""
        defaults = self._get_default_config()
        try:
            if self.config_path.exists():
                with self.config_path.open("r", encoding="utf-8") as f:
                    loaded_config = json.load(f)

                config = _merge_dicts(defaults, loaded_config)
                config["custom_rules"] = config.get("custom_rules", [])

                valid, message = Validators.validate_config_structure(config)
                if not valid:
                    raise ConfigurationError(f"Invalid config structure: {message}")

                if config != loaded_config:
                    self._write_config(config, create_backup=False)

                logger.info(f"Config loaded: {self.config_path}")
                return config
            else:
                logger.warning(f"Config not found: {self.config_path}")
                self._write_config(defaults, create_backup=False)
                logger.info(f"Created default config: {self.config_path}")
                return defaults
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            self._write_config(defaults, create_backup=self.config_path.exists())
            logger.info(f"Rebuilt default config after load failure: {self.config_path}")
            return defaults
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration settings from packaged template with safe fallback."""
        return get_default_config_template()

    def _write_config(self, config: Dict[str, Any], create_backup: bool = True) -> bool:
        """Persist config to disk with optional backup of current file."""
        try:
            if create_backup and self.config_path.exists():
                backup_path = Path(str(self.config_path) + ".backup")
                shutil.copy2(self.config_path, backup_path)

            with self.config_path.open("w", encoding="utf-8") as f:
                json.dump(config, f, indent=2)

            return True
        except Exception as exc:
            logger.error(f"Error writing config file: {exc}")
            return False
    
    def save_config(self) -> bool:
        """Save configuration to the JSON file with backup."""
        try:
            self.config = _merge_dicts(self._get_default_config(), self.config)
            self.config["custom_rules"] = self.config.get("custom_rules", [])

            valid, message = Validators.validate_config_structure(self.config)
            if not valid:
                raise ConfigurationError(f"Cannot save invalid config: {message}")

            if not self._write_config(self.config, create_backup=True):
                return False
                
            logger.info(f"Config saved: {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get config value (supports dot notation)"""
        keys = key.split('.')
        value = self.config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """Set config value (supports dot notation)"""
        keys = key.split('.')
        config = self.config
        try:
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            config[keys[-1]] = value
            return True
        except Exception as e:
            logger.error(f"Error setting config value: {e}")
            return False