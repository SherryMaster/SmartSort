"""
Configuration manager for SmartSort application.
This module provides functionality to load and manage configuration settings for the SmartSort application.
"""

import json
import logging
import shutil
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
    import sys

    if getattr(sys, "frozen", False):
        from .constants import user_data_dir

        return user_data_dir() / "config.json"
    return Path(__file__).parent.parent / "config.json"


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
        try:
            if self.config_path.exists():
                with self.config_path.open('r') as f:
                    config = json.load(f)

                valid, message = Validators.validate_config_structure(config)
                if not valid:
                    raise ConfigurationError(f"Invalid config structure: {message}")

                logger.info(f"Config loaded: {self.config_path}")
                return config
            else:
                logger.warning(f"Config not found: {self.config_path}")
                return self._get_default_config()
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration settings."""
        return {
            "version": "1.0.0",
            "application": {
                "name": "SmartSort",
                "auto_start": False
            },
            "monitoring": {
                "enabled": False,
                "target_directory": ""
            },
            "categories": {},
            "custom_rules": []
        }
    
    def save_config(self) -> bool:
        """Save configuration to the JSON file with backup."""
        try:
            valid, message = Validators.validate_config_structure(self.config)
            if not valid:
                raise ConfigurationError(f"Cannot save invalid config: {message}")

            if self.config_path.exists():
                backup_path = Path(str(self.config_path) + ".backup")
                shutil.copy2(self.config_path, backup_path)
            
            with self.config_path.open('w') as f:
                json.dump(self.config, f, indent=2)
                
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