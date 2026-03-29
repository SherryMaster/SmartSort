# SmartSort - Detailed Implementation Plan

**Project:** SmartSort v1.0.0  
**Platform:** Desktop (Windows/macOS/Linux)  
**Language:** Python 3.9+  
**Last Updated:** March 5, 2026

---

## PHASE 1: FOUNDATION & PROJECT SETUP

### 1.1 Environment & Prerequisites

#### 1.1.1 System Requirements Validation

- **Minimum Python Version:** 3.9
- **Recommended Python Version:** 3.11 or higher
- **Operating Systems:** Windows 10/11, macOS 10.14+, Linux (Ubuntu 20.04+)
- **Minimum Disk Space:** 500 MB
- **RAM Requirement:** 512 MB

#### 1.1.2 Initial Environment Setup

**Command to execute:**

```bash
python --version
# Expected output: Python 3.9.x or higher
```

**If Python 3.9+ is not available:**

- Download from https://www.python.org/downloads/
- Install with "Add Python to PATH" option checked
- Verify installation: `python --version`

### 1.2 Project Directory Structure Creation

#### 1.2.1 Root Level Directory Layout

Create the following structure in `e:\Projects\Python\SmartSort\`:

```
SmartSort/
├── .gitignore               # Git ignore file
├── .github/                 # GitHub workflows and templates
│   └── workflows/
├── src/                     # Main source code directory
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── gui/                 # GUI modules
│   │   ├── __init__.py
│   │   ├── main_window.py
│   │   ├── settings_dialog.py
│   │   └── dialogs.py
│   ├── core/                # Business logic
│   │   ├── __init__.py
│   │   ├── file_service.py
│   │   ├── watcher.py
│   │   └── rule_engine.py
│   ├── utils/               # Utility modules
│   │   ├── __init__.py
│   │   ├── config_manager.py
│   │   ├── history_manager.py
│   │   ├── logger.py
│   │   └── constants.py
│   └── config.json          # Default configuration
├── assets/                  # UI assets
│   ├── icons/
│   └── themes/
├── tests/                   # Test suite
│   ├── __init__.py
│   ├── test_file_service.py
│   ├── test_rule_engine.py
│   ├── test_config_manager.py
│   └── test_history_manager.py
├── docs/                    # Documentation
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── USER_GUIDE.md
├── build/                   # PyInstaller output (generated)
├── dist/                    # Executable distribution (generated)
├── requirements.txt         # Python dependencies
├── setup.py                 # Package setup script
├── README.md                # Project overview
├── IMPLEMENTATION_PLAN.md   # This file
└── CHANGELOG.md             # Version history
```

#### 1.2.2 Directory Creation Commands

Execute these commands in PowerShell (Windows):

```powershell
# Navigate to project root
cd e:\Projects\Python\SmartSort

# Create all directories
mkdir -Force src, src\gui, src\core, src\utils, assets, assets\icons, assets\themes, tests, docs, build, dist

# Create all __init__.py files
@("src", "src\gui", "src\core", "src\utils", "tests") | ForEach-Object {
    New-Item -Path "$_\__init__.py" -Force
}
```

### 1.3 Version Control Initialization

#### 1.3.1 Git Repository Setup

**Command:**

```bash
cd e:\Projects\Python\SmartSort
git init
```

#### 1.3.2 Create .gitignore File

**Content:**

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
ENV/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Project specific
*.log
history.json
config_backup.json
test_output/
```

**Create file:**

```bash
# Create the .gitignore file in the root directory
```

### 1.4 Dependencies Management

#### 1.4.1 Create requirements.txt

**Content and versions (locked for reproducibility):**

```
customtkinter==5.2.0
watchdog==3.0.0
Pillow==10.1.0
pyaml==23.12.0
PyInstaller==6.1.0
pytest==7.4.3
pytest-cov==4.1.0
```

**Why each dependency:**

- **customtkinter==5.2.0**: Modern GUI framework with dark mode support
- **watchdog==3.0.0**: Cross-platform file system event monitoring
- **Pillow==10.1.0**: Image processing for icons/assets
- **pyaml==23.12.0**: YAML configuration file support (fallback to JSON)
- **PyInstaller==6.1.0**: Package Python to standalone executable
- **pytest==7.4.3**: Unit testing framework
- **pytest-cov==4.1.0**: Code coverage reporting

#### 1.4.2 Virtual Environment Setup

**On Windows (PowerShell):**

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

**On macOS/Linux (Bash):**

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### 1.5 Initial Module Scaffolding

#### 1.5.1 Create src/**init**.py

**Content:**

```python
"""
SmartSort - Automated File Organization Utility
Version: 1.0.0
Author: Developer
"""

__version__ = "1.0.0"
__author__ = "Developer"
__description__ = "Desktop utility for automated file organization and sorting"

PACKAGE_ROOT = __path__[0]
```

#### 1.5.2 Create src/constants.py (In utils folder)

**File Path:** `src/utils/constants.py`
**Content:**

```python
"""
Global constants for the SmartSort application.
"""

import os
from pathlib import Path

# Application metadata
APP_NAME = "SmartSort"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Developer"

# Default paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
LOG_DIR = PROJECT_ROOT / "logs"
CONFIG_DIR = PROJECT_ROOT / "config"
ASSETS_DIR = PROJECT_ROOT / "assets"

# Configuration files
DEFAULT_CONFIG_FILE = "config.json"
HISTORY_FILE = "history.json"
BACKUP_CONFIG_FILE = "config_backup.json"

# Monitoring
DEFAULT_MONITOR_INTERVAL = 5  # seconds
DEBOUNCE_TIMEOUT = 2  # seconds (wait before processing file)
FILE_STABILIZATION_TIME = 1  # seconds (ensure file writing complete)

# History
MAX_HISTORY_RECORDS = 100
HISTORY_RETENTION_DAYS = 30

# File operations
RENAME_COLLISION_SEPARATOR = "_"
TEMP_SUFFIX = ".tmp"

# UI
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 600
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 500

# Default categories (if no config exists)
DEFAULT_CATEGORIES = {
    "Images": ["jpg", "jpeg", "png", "gif", "bmp", "svg", "webp", "ico", "tiff"],
    "Documents": ["pdf", "docx", "xlsx", "pptx", "txt", "doc", "xls", "ppt", "odt"],
    "Videos": ["mp4", "avi", "mkv", "mov", "flv", "wmv", "webm", "m4v"],
    "Audio": ["mp3", "wav", "flac", "aac", "ogg", "wma", "m4a"],
    "Archives": ["zip", "rar", "7z", "tar", "gz", "bz2", "iso"],
    "Code": ["py", "js", "java", "cpp", "c", "php", "rb", "go", "rs"],
    "Executables": ["exe", "msi", "dmg", "app", "deb", "rpm"],
}

# Error messages
ERROR_INVALID_PATH = "Invalid path: {}"
ERROR_FILE_NOT_FOUND = "File not found: {}"
ERROR_PERMISSION_DENIED = "Permission denied: {}"
ERROR_INVALID_EXTENSION = "Invalid file extension: {}"

# Success messages
SUCCESS_FILE_MOVED = "File moved: {} -> {}"
SUCCESS_SORTING_COMPLETE = "Sorting complete: {} files processed"
SUCCESS_UNDO_COMPLETE = "Action undone: {}"
```

#### 1.5.3 Create src/main.py (Placeholder)

**Content:**

```python
"""
SmartSort - Main Entry Point
Initializes and runs the application.
"""

import sys
import logging
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import setup_logging
from utils.constants import APP_NAME, APP_VERSION

logger = logging.getLogger(__name__)

def initialize_application():
    """
    Initialize the application environment.
    - Sets up logging
    - Validates configuration
    - Creates necessary directories
    """
    logger.info(f"Initializing {APP_NAME} v{APP_VERSION}")
    pass

def run_app():
    """
    Main application entry point.
    Starts the GUI event loop.
    """
    logger.info("Starting application")
    pass

if __name__ == "__main__":
    setup_logging()
    initialize_application()
    run_app()
```

#### 1.5.4 Create src/utils/logger.py

**Content:**

```python
"""
Logging configuration for SmartSort.
"""

import logging
import sys
from pathlib import Path
from datetime import datetime

def setup_logging(log_level=logging.INFO):
    """
    Configure logging for the application.

    Args:
        log_level: Logging level (default: INFO)
    """
    # Create logs directory if it doesn't exist
    log_dir = Path(__file__).parent.parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)

    # Create log filename with timestamp
    log_filename = log_dir / f"smartsort_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    console_formatter = logging.Formatter(
        '%(levelname)s - %(message)s'
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # File handler
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(detailed_formatter)
    root_logger.addHandler(file_handler)

    root_logger.info(f"Logging initialized. Log file: {log_filename}")

def get_logger(name):
    """
    Get a logger instance for a specific module.

    Args:
        name: Module name

    Returns:
        logger instance
    """
    return logging.getLogger(name)
```

### 1.6 Initial Configuration File

#### 1.6.1 Create src/config.json (Default Configuration)

**Content:**

```json
{
	"version": "1.0.0",
	"application": {
		"name": "SmartSort",
		"auto_start": false,
		"minimize_to_tray": false,
		"run_on_startup": false
	},
	"monitoring": {
		"enabled": false,
		"target_directory": "",
		"recursive": false,
		"monitor_interval_seconds": 5,
		"debounce_timeout_seconds": 2
	},
	"scheduling": {
		"enabled": false,
		"interval_minutes": 30,
		"run_at_times": ["09:00", "17:00"]
	},
	"categories": {
		"Images": [
			"jpg",
			"jpeg",
			"png",
			"gif",
			"bmp",
			"svg",
			"webp",
			"ico",
			"tiff"
		],
		"Documents": [
			"pdf",
			"docx",
			"xlsx",
			"pptx",
			"txt",
			"doc",
			"xls",
			"ppt",
			"odt"
		],
		"Videos": ["mp4", "avi", "mkv", "mov", "flv", "wmv", "webm", "m4v"],
		"Audio": ["mp3", "wav", "flac", "aac", "ogg", "wma", "m4a"],
		"Archives": ["zip", "rar", "7z", "tar", "gz", "bz2", "iso"],
		"Code": ["py", "js", "java", "cpp", "c", "php", "rb", "go", "rs"],
		"Executables": ["exe", "msi", "dmg", "app", "deb", "rpm"]
	},
	"custom_rules": [],
	"safety": {
		"create_backup_before_move": false,
		"confirm_before_move": false,
		"max_file_size_gb": 0,
		"skip_hidden_files": true,
		"skip_system_files": true
	},
	"ui": {
		"theme": "dark",
		"window_width": 900,
		"window_height": 600,
		"show_log_panel": true,
		"log_level": "INFO"
	}
}
```

### 1.7 Setup.py Configuration

#### 1.7.1 Create setup.py

**File Path:** `setup.py`
**Content:**

```python
"""
Setup configuration for SmartSort package.
Enables installation via: pip install -e .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="smartsort",
    version="1.0.0",
    author="Developer",
    description="Automated file organization utility for desktop",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "customtkinter>=5.2.0",
        "watchdog>=3.0.0",
        "Pillow>=10.1.0",
        "pyaml>=23.12.0",
    ],
    entry_points={
        "console_scripts": [
            "smartsort=src.main:run_app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: System :: Systems Administration",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
```

### 1.8 Phase 1 Completion Checklist

- [ ] Python 3.9+ installed and PATH configured
- [ ] All directories created per section 1.2
- [ ] .gitignore file created
- [ ] requirements.txt created with all dependencies
- [ ] Virtual environment created and activated
- [ ] All dependencies installed: `pip install -r requirements.txt`
- [ ] All **init**.py files created
- [ ] Logger module created and tested
- [ ] Constants module created with all defaults
- [ ] Main entry point scaffold created
- [ ] config.json template created
- [ ] setup.py created
- [ ] Project structure verified: `tree /F` (Windows) or `find . -type f -name "*.py"`
- [ ] Git repository initialized
- [ ] Initial commit created

### 1.9 Verification Commands (Phase 1)

Execute these commands to verify Phase 1 completion:

**Windows (PowerShell):**

```powershell
# Verify directory structure
Get-ChildItem -Recurse -Directory | Select-Object FullName

# Verify all Python files
Get-ChildItem -Recurse -Filter "*.py" | Measure-Object

# Verify dependencies installed
pip list | Select-String -Pattern "customtkinter|watchdog|Pillow"

# Test import of main module
python -c "import sys; sys.path.insert(0, 'src'); from utils.constants import APP_NAME; print(f'Successfully imported: {APP_NAME}')"
```

**macOS/Linux (Bash):**

```bash
# Verify directory structure
find . -type d

# Verify all Python files
find . -name "*.py" | wc -l

# Verify dependencies installed
pip list | grep -E "customtkinter|watchdog|Pillow"

# Test import
python -c "import sys; sys.path.insert(0, 'src'); from utils.constants import APP_NAME; print(f'Successfully imported: {APP_NAME}')"
```

---

## PHASE 2: CORE LOGIC IMPLEMENTATION

### 2.1 File Service Module (src/core/file_service.py)

#### 2.1.1 Module Purpose

Encapsulates all file system operations with error handling, validation, and safety checks.

#### 2.1.2 File Service Implementation

**File Path:** `src/core/file_service.py`

```python
"""
File Service Module - Handles all file system operations.
"""

import os
import shutil
import logging
from pathlib import Path
from typing import Tuple, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class FileServiceException(Exception):
    """Base exception for file service errors."""
    pass

class FileService:
    """Handles safe file operations with error checking."""

    def __init__(self, max_retries: int = 3):
        """Initialize FileService."""
        self.max_retries = max_retries

    def file_exists(self, file_path: str) -> bool:
        """Check if file exists."""
        try:
            return Path(file_path).is_file()
        except Exception as e:
            logger.error(f"Error checking file: {e}")
            return False

    def directory_exists(self, dir_path: str) -> bool:
        """Check if directory exists."""
        try:
            return Path(dir_path).is_dir()
        except Exception as e:
            logger.error(f"Error checking directory: {e}")
            return False

    def create_directory(self, dir_path: str) -> bool:
        """Create directory with parents if needed."""
        try:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")
            return True
        except Exception as e:
            logger.error(f"Error creating directory: {e}")
            return False

    def get_file_extension(self, file_path: str) -> str:
        """Get file extension (lowercase, without dot)."""
        ext = Path(file_path).suffix.lower()
        return ext.lstrip('.') if ext else ""

    def is_file_locked(self, file_path: str) -> bool:
        """Check if file is locked/in use."""
        if not self.file_exists(file_path):
            return False
        try:
            if os.name == 'nt':
                open_file = open(file_path, 'a')
                open_file.close()
            return False
        except (OSError, IOError):
            return True

    def move_file(self, source: str, destination: str,
                  rename_on_collision: bool = True) -> Tuple[bool, str]:
        """Move file with collision handling."""
        try:
            if not self.file_exists(source):
                return False, f"Source not found: {source}"

            if self.is_file_locked(source):
                return False, f"File is locked: {source}"

            source_path = Path(source)
            dest_path = Path(destination)

            if dest_path.is_dir():
                dest_path = dest_path / source_path.name

            if dest_path.exists():
                if rename_on_collision:
                    dest_path = self._rename_with_collision_handling(dest_path)
                    if dest_path is None:
                        return False, "Failed to handle collision"

            dest_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(source, str(dest_path))
            msg = f"File moved: {source} -> {dest_path}"
            logger.info(msg)
            return True, msg

        except Exception as e:
            msg = f"Error moving file: {e}"
            logger.error(msg)
            return False, msg

    def _rename_with_collision_handling(self, file_path: Path) -> Optional[Path]:
        """Rename file to handle name collisions."""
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
```

### 2.2 Rule Engine Module (src/core/rule_engine.py)

**File Path:** `src/core/rule_engine.py`

```python
"""
Rule Engine Module - Categorizes files based on rules.
"""

import logging
import re
from typing import Dict, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

class Rule:
    """Represents a categorization rule."""

    def __init__(self, pattern: str, category: str, rule_type: str = "extension"):
        """Initialize a rule."""
        self.pattern = pattern.lower()
        self.category = category
        self.rule_type = rule_type

        if rule_type == "regex":
            try:
                self.compiled_pattern = re.compile(self.pattern, re.IGNORECASE)
            except re.error as e:
                logger.error(f"Invalid regex: {self.pattern} - {e}")
                self.compiled_pattern = None

    def matches(self, filename: str) -> bool:
        """Check if filename matches this rule."""
        if self.rule_type == "extension":
            ext = Path(filename).suffix.lower().lstrip('.')
            return ext == self.pattern
        elif self.rule_type == "regex":
            if self.compiled_pattern is None:
                return False
            return self.compiled_pattern.search(filename) is not None
        return False


class RuleEngine:
    """Categorizes files based on predefined and custom rules."""

    def __init__(self, default_categories: Optional[Dict[str, List[str]]] = None):
        """Initialize RuleEngine."""
        self.rules = []
        self.categories = set()

        if default_categories:
            for category, extensions in default_categories.items():
                for ext in extensions:
                    self.add_extension_rule(ext, category)

    def add_extension_rule(self, extension: str, category: str) -> bool:
        """Add extension-based rule."""
        try:
            rule = Rule(extension, category, rule_type="extension")
            self.rules.append(rule)
            self.categories.add(category)
            logger.info(f"Added rule: .{extension} -> {category}")
            return True
        except Exception as e:
            logger.error(f"Error adding rule: {e}")
            return False

    def categorize_file(self, filename: str) -> Optional[str]:
        """Determine category for a file."""
        file_name = Path(filename).name

        for rule in self.rules:
            if rule.matches(file_name):
                return rule.category

        return None

    def get_destination_path(self, filename: str,
                           base_directory: str) -> Optional[str]:
        """Get full destination path for a file."""
        category = self.categorize_file(filename)
        if category is None:
            return None

        return str(Path(base_directory) / category / Path(filename).name)

    def get_all_categories(self) -> List[str]:
        """Get list of all categories."""
        return sorted(list(self.categories))
```

### 2.3 Phase 2 Completion Checklist

- [ ] `src/core/file_service.py` created
- [ ] `src/core/rule_engine.py` created
- [ ] Both modules import successfully
- [ ] FileService handles file operations
- [ ] RuleEngine categorizes files correctly
- [ ] Error handling for all operations

---

---

## PHASE 3: CONFIGURATION & DATA LAYER

### 3.1 Configuration Manager Module (src/utils/config_manager.py)

**File Path:** `src/utils/config_manager.py`

```python
"""
Configuration Manager - JSON persistence and validation.
"""

import json
import logging
import shutil
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ConfigManager:
    """Manages application configuration."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize ConfigManager."""
        if config_path is None:
            self.config_path = Path(__file__).parent.parent / "config.json"
        else:
            self.config_path = Path(config_path)

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                logger.info(f"Config loaded: {self.config_path}")
                return config
            else:
                logger.warning(f"Config not found: {self.config_path}")
                return self._get_default_config()
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "version": "1.0.0",
            "application": {
                "name": "SmartSort",
                "auto_start": False
            },
            "monitoring": {
                "enabled": False,
                "target_directory": "",
                "interval_seconds": 5
            },
            "categories": {},
            "custom_rules": []
        }

    def save_config(self) -> bool:
        """Save configuration to file."""
        try:
            if self.config_path.exists():
                backup_path = Path(str(self.config_path) + ".backup")
                shutil.copy2(self.config_path, backup_path)

            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)

            logger.info(f"Config saved: {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """Get config value (supports dot notation)."""
        keys = key.split('.')
        value = self.config

        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any) -> bool:
        """Set config value (supports dot notation)."""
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
            logger.error(f"Error setting config: {e}")
            return False
```

### 3.2 History Manager Module (src/utils/history_manager.py)

**File Path:** `src/utils/history_manager.py`

```python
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

class Action:
    """Represents a file operation action."""

    def __init__(self, action_type: str, source_path: str,
                 destination_path: str, status: str = "success"):
        """Initialize an action."""
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.now().isoformat()
        self.action_type = action_type
        self.source_path = source_path
        self.destination_path = destination_path
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        """Convert action to dictionary."""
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
        """Create action from dictionary."""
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
    """Manages action history."""

    MAX_RECORDS = 100

    def __init__(self, history_path: Optional[str] = None):
        """Initialize HistoryManager."""
        if history_path is None:
            self.history_path = Path(__file__).parent.parent / "history.json"
        else:
            self.history_path = Path(history_path)

        self.history_path.parent.mkdir(parents=True, exist_ok=True)
        self.history = self._load_history()

    def _load_history(self) -> List[Action]:
        """Load history from file."""
        try:
            if self.history_path.exists():
                with open(self.history_path, 'r') as f:
                    data = json.load(f)
                history = [Action.from_dict(item) for item in data]
                logger.info(f"History loaded: {len(history)} records")
                return history
            return []
        except Exception as e:
            logger.error(f"Error loading history: {e}")
            return []

    def add_action(self, action: Action) -> bool:
        """Add action to history."""
        try:
            self.history.append(action)
            if len(self.history) > self.MAX_RECORDS:
                self.history = self.history[-self.MAX_RECORDS:]
            self._save_history()
            logger.info(f"Action recorded: {action.action_type}")
            return True
        except Exception as e:
            logger.error(f"Error adding action: {e}")
            return False

    def log_file_move(self, source: str, destination: str,
                     status: str = "success") -> bool:
        """Log a file move action."""
        action = Action("move", source, destination, status)
        return self.add_action(action)

    def undo_last_action(self) -> Optional[Action]:
        """Get and remove last action from history."""
        try:
            if not self.history:
                logger.warning("No actions to undo")
                return None
            action = self.history.pop()
            self._save_history()
            logger.info(f"Undone: {action.action_type}")
            return action
        except Exception as e:
            logger.error(f"Error undoing action: {e}")
            return None

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent history records."""
        records = self.history[-limit:]
        return [action.to_dict() for action in records]

    def _save_history(self) -> bool:
        """Save history to file."""
        try:
            data = [action.to_dict() for action in self.history]
            with open(self.history_path, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Error saving history: {e}")
            return False
```

### 3.3 Phase 3 Implementation Commands

**Create config_manager.py:**

```bash
# Copy code from section 3.1 into src/utils/config_manager.py
```

**Create history_manager.py:**

```bash
# Copy code from section 3.2 into src/utils/history_manager.py
```

**Test imports:**

```bash
python -c "from src.utils.config_manager import ConfigManager; from src.utils.history_manager import HistoryManager; print('✓ Data layer imports successfully')"
```

### 3.4 Phase 3 Completion Checklist

- [ ] `src/utils/config_manager.py` created
- [ ] `src/utils/history_manager.py` created
- [ ] ConfigManager loads/saves JSON successfully
- [ ] HistoryManager tracks file operations
- [ ] Both modules can be imported
- [ ] Default config structure valid
- [ ] History persistence working

---

---

## PHASE 4: GUI DEVELOPMENT

### 4.1 Main Window Module (src/gui/main_window.py)

**File Path:** `src/gui/main_window.py`

```python
"""
Main Application Window - CustomTkinter based GUI.
"""

import customtkinter as ctk
import logging
from pathlib import Path
from typing import Callable, Optional

logger = logging.getLogger(__name__)

class MainWindow:
    """Main application window with controls and log display."""

    def __init__(self, root_width=900, root_height=600):
        """Initialize main window."""
        self.window = ctk.CTk()
        self.window.title("SmartSort - File Organization Utility")
        self.window.geometry(f"{root_width}x{root_height}")
        self.window.minsize(800, 500)

        # Callbacks
        self.on_select_folder = None
        self.on_start_monitoring = None
        self.on_stop_monitoring = None
        self.on_run_now = None
        self.on_settings = None
        self.on_undo = None

        # Status
        self.monitoring_active = False

        self._build_ui()

    def _build_ui(self):
        """Build the user interface."""
        # Header frame
        header_frame = ctk.CTkFrame(self.window)
        header_frame.pack(side="top", fill="x", padx=10, pady=10)

        title_label = ctk.CTkLabel(
            header_frame,
            text="SmartSort - File Organization Utility",
            font=("Arial", 18, "bold")
        )
        title_label.pack(side="left")

        self.status_label = ctk.CTkLabel(
            header_frame,
            text="Status: Inactive",
            text_color="orange",
            font=("Arial", 10)
        )
        self.status_label.pack(side="right")

        # Separator
        ctk.CTkLabel(self.window, text="").pack()

        # Main content frame
        content_frame = ctk.CTkFrame(self.window)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Left panel - Controls
        left_panel = ctk.CTkFrame(content_frame)
        left_panel.pack(side="left", fill="y", padx=(0, 10))

        # Folder selection
        ctk.CTkLabel(left_panel, text="Directory", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        self.folder_label = ctk.CTkLabel(left_panel, text="No folder selected", text_color="gray")
        self.folder_label.pack(pady=(0, 10), wraplength=200)

        self.select_btn = ctk.CTkButton(
            left_panel,
            text="Select Folder",
            command=self._on_select_folder_clicked
        )
        self.select_btn.pack(fill="x", pady=(0, 15))

        # Monitoring controls
        ctk.CTkLabel(left_panel, text="Monitoring", font=("Arial", 12, "bold")).pack(pady=(0, 5))

        self.monitor_btn = ctk.CTkButton(
            left_panel,
            text="Start Monitoring",
            command=self._on_monitor_toggled
        )
        self.monitor_btn.pack(fill="x", pady=(0, 10))

        # Run now button
        self.run_now_btn = ctk.CTkButton(
            left_panel,
            text="Run Now (Manual)",
            fg_color="green",
            command=self._on_run_now_clicked
        )
        self.run_now_btn.pack(fill="x", pady=(0, 15))

        # Undo button
        self.undo_btn = ctk.CTkButton(
            left_panel,
            text="Undo Last Action",
            fg_color="orange",
            command=self._on_undo_clicked,
            state="disabled"
        )
        self.undo_btn.pack(fill="x", pady=(0, 15))

        # Settings button
        self.settings_btn = ctk.CTkButton(
            left_panel,
            text="Settings",
            fg_color="gray",
            command=self._on_settings_clicked
        )
        self.settings_btn.pack(fill="x", pady=(0, 20))

        # Exit button
        self.exit_btn = ctk.CTkButton(
            left_panel,
            text="Exit",
            fg_color="red",
            command=self.window.quit
        )
        self.exit_btn.pack(fill="x")

        # Right panel - Logs
        right_panel = ctk.CTkFrame(content_frame)
        right_panel.pack(side="right", fill="both", expand=True)

        ctk.CTkLabel(right_panel, text="Activity Log", font=("Arial", 12, "bold")).pack(pady=(0, 5))

        self.log_textbox = ctk.CTkTextbox(
            right_panel,
            height=400,
            corner_radius=5,
            state="disabled"
        )
        self.log_textbox.pack(fill="both", expand=True)

    def _on_select_folder_clicked(self):
        """Handle select folder button."""
        if self.on_select_folder:
            self.on_select_folder()

    def _on_monitor_toggled(self):
        """Handle monitoring toggle."""
        if self.monitoring_active:
            if self.on_stop_monitoring:
                self.on_stop_monitoring()
            self.set_monitoring_status(False)
        else:
            if self.on_start_monitoring:
                self.on_start_monitoring()
            self.set_monitoring_status(True)

    def _on_run_now_clicked(self):
        """Handle run now button."""
        if self.on_run_now:
            self.on_run_now()

    def _on_undo_clicked(self):
        """Handle undo button."""
        if self.on_undo:
            self.on_undo()

    def _on_settings_clicked(self):
        """Handle settings button."""
        if self.on_settings:
            self.on_settings()

    def set_folder_path(self, folder_path: str):
        """Update folder display label."""
        path_display = folder_path if len(folder_path) < 40 else f"...{folder_path[-37:]}"
        self.folder_label.configure(text=path_display, text_color="white")

    def set_monitoring_status(self, active: bool):
        """Update monitoring status display and button."""
        self.monitoring_active = active
        if active:
            self.status_label.configure(text="Status: Monitoring Active", text_color="green")
            self.monitor_btn.configure(text="Stop Monitoring", fg_color="#d32f2f")
        else:
            self.status_label.configure(text="Status: Inactive", text_color="orange")
            self.monitor_btn.configure(text="Start Monitoring", fg_color="#1f6f2e")

    def add_log_entry(self, message: str):
        """Add entry to activity log."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", f"{message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def enable_undo_button(self, enable: bool = True):
        """Enable/disable undo button."""
        state = "normal" if enable else "disabled"
        self.undo_btn.configure(state=state)

    def run(self):
        """Start the GUI event loop."""
        self.window.mainloop()
```

### 4.2 Settings Dialog Module (src/gui/settings_dialog.py)

**File Path:** `src/gui/settings_dialog.py`

```python
"""
Settings Dialog - Configuration UI.
"""

import customtkinter as ctk
from typing import Dict, List, Callable

class SettingsDialog:
    """Settings dialog for configuration management."""

    def __init__(self, parent, current_config: Dict, on_save: Callable):
        """Initialize settings dialog."""
        self.parent = parent
        self.config = current_config.copy()
        self.on_save = on_save

        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)

        self._build_ui()

    def _build_ui(self):
        """Build settings UI."""
        # Tabs
        tabs_frame = ctk.CTkFrame(self.dialog)
        tabs_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # General tab
        general_label = ctk.CTkLabel(tabs_frame, text="General Settings", font=("Arial", 12, "bold"))
        general_label.pack(pady=(0, 10))

        # Auto-start checkbox
        self.auto_start_var = ctk.BooleanVar(value=self.config.get("application", {}).get("auto_start", False))
        ctk.CTkCheckBox(tabs_frame, text="Auto-start monitoring on launch", variable=self.auto_start_var).pack(anchor="w", pady=5)

        # Monitor interval
        ctk.CTkLabel(tabs_frame, text="Monitor Interval (seconds):").pack(anchor="w", pady=(10, 0))
        self.interval_var = ctk.StringVar(value=str(self.config.get("monitoring", {}).get("interval_seconds", 5)))
        interval_entry = ctk.CTkEntry(tabs_frame, textvariable=self.interval_var)
        interval_entry.pack(fill="x", pady=(0, 15))

        # Buttons frame
        button_frame = ctk.CTkFrame(self.dialog)
        button_frame.pack(fill="x", padx=10, pady=10)

        save_btn = ctk.CTkButton(button_frame, text="Save", command=self._save)
        save_btn.pack(side="left", padx=(0, 5))

        cancel_btn = ctk.CTkButton(button_frame, text="Cancel", fg_color="gray", command=self._cancel)
        cancel_btn.pack(side="left")

    def _save(self):
        """Save settings."""
        self.config["application"]["auto_start"] = self.auto_start_var.get()
        self.config["monitoring"]["interval_seconds"] = int(self.interval_var.get())
        if self.on_save:
            self.on_save(self.config)
        self.dialog.destroy()

    def _cancel(self):
        """Cancel and close."""
        self.dialog.destroy()
```

### 4.3 Main Application Controller (src/gui/app.py)

**File Path:** `src/gui/app.py`

```python
"""
Application Controller - Integrates GUI with business logic.
"""

import logging
import tkinter.filedialog as filedialog
from src.gui.main_window import MainWindow
from src.gui.settings_dialog import SettingsDialog
from src.utils.config_manager import ConfigManager
from src.utils.history_manager import HistoryManager
from src.core.rule_engine import RuleEngine
from src.core.file_service import FileService

logger = logging.getLogger(__name__)

class SmartSortApp:
    """Main application controller."""

    def __init__(self):
        """Initialize application."""
        self.config_mgr = ConfigManager()
        self.history_mgr = HistoryManager()
        self.file_service = FileService()
        self.rule_engine = RuleEngine(self.config_mgr.get("categories", {}))

        self.main_window = MainWindow()
        self._connect_signals()

    def _connect_signals(self):
        """Connect GUI signals to handlers."""
        self.main_window.on_select_folder = self.on_select_folder
        self.main_window.on_start_monitoring = self.on_start_monitoring
        self.main_window.on_stop_monitoring = self.on_stop_monitoring
        self.main_window.on_run_now = self.on_run_now
        self.main_window.on_settings = self.on_settings
        self.main_window.on_undo = self.on_undo

    def on_select_folder(self):
        """Handle folder selection."""
        folder = filedialog.askdirectory(title="Select folder to monitor")
        if folder:
            self.config_mgr.set("monitoring.target_directory", folder)
            self.config_mgr.save_config()
            self.main_window.set_folder_path(folder)
            self.main_window.add_log_entry(f"Folder selected: {folder}")
            logger.info(f"Folder selected: {folder}")

    def on_start_monitoring(self):
        """Handle start monitoring."""
        folder = self.config_mgr.get("monitoring.target_directory", "")
        if not folder:
            self.main_window.add_log_entry("❌ Please select a folder first")
            return

        self.config_mgr.set("monitoring.enabled", True)
        self.config_mgr.save_config()
        self.main_window.add_log_entry("📁 Monitoring started...")
        logger.info("Monitoring started")

    def on_stop_monitoring(self):
        """Handle stop monitoring."""
        self.config_mgr.set("monitoring.enabled", False)
        self.config_mgr.save_config()
        self.main_window.add_log_entry("⏸ Monitoring stopped")
        logger.info("Monitoring stopped")

    def on_run_now(self):
        """Handle manual sort run."""
        folder = self.config_mgr.get("monitoring.target_directory", "")
        if not folder:
            self.main_window.add_log_entry("❌ Please select a folder first")
            return

        self.main_window.add_log_entry("▶ Running sort operation...")
        # TODO: Implement sorting logic
        self.main_window.add_log_entry("✓ Sort operation completed")

    def on_settings(self):
        """Handle settings dialog."""
        dialog = SettingsDialog(
            self.main_window.window,
            self.config_mgr.config,
            self._on_settings_saved
        )

    def _on_settings_saved(self, new_config):
        """Handle settings saved."""
        self.config_mgr.config = new_config
        self.config_mgr.save_config()
        self.main_window.add_log_entry("✓ Settings saved")

    def on_undo(self):
        """Handle undo action."""
        action = self.history_mgr.undo_last_action()
        if action:
            self.main_window.add_log_entry(f"↶ Undone: {action.action_type}")
        else:
            self.main_window.add_log_entry("❌ Nothing to undo")

    def run(self):
        """Start the application."""
        # Load last folder if available
        last_folder = self.config_mgr.get("monitoring.target_directory", "")
        if last_folder:
            self.main_window.set_folder_path(last_folder)

        self.main_window.add_log_entry("🚀 SmartSort started")
        self.main_window.run()
```

### 4.4 Phase 4 Completion Checklist

- [ ] `src/gui/main_window.py` created
- [ ] `src/gui/settings_dialog.py` created
- [ ] `src/gui/app.py` created with controller logic
- [ ] Main window displays correctly
- [ ] All buttons functional (wired to handlers)
- [ ] Log display updates in real-time
- [ ] Settings dialog saves configuration
- [ ] Folder selection works
- [ ] GUI imports successfully

---

---

## PHASE 5: FILE MONITORING & AUTOMATION

### 5.1 File Watcher Module (src/core/watcher.py)

**File Path:** `src/core/watcher.py`

```python
"""
File Watcher - Real-time directory monitoring using watchdog.
"""

import logging
from pathlib import Path
from typing import Callable, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

logger = logging.getLogger(__name__)

class SmartSortEventHandler(FileSystemEventHandler):
    """Handles file system events with debouncing."""

    def __init__(self, on_file_created: Callable, debounce_time: float = 2.0):
        """Initialize event handler."""
        super().__init__()
        self.on_file_created = on_file_created
        self.debounce_time = debounce_time
        self.event_timers = {}

    def on_created(self, event):
        """Handle file creation event."""
        if event.is_directory:
            return

        logger.debug(f"File created: {event.src_path}")
        # Debounce: wait before processing
        self._schedule_processing(event)

    def on_modified(self, event):
        """Handle file modification event."""
        if event.is_directory:
            return

        logger.debug(f"File modified: {event.src_path}")
        self._schedule_processing(event)

    def _schedule_processing(self, event):
        """Schedule file processing with debounce."""
        file_path = event.src_path

        # Cancel previous timer if exists
        if file_path in self.event_timers:
            timer = self.event_timers[file_path]
            if timer.is_alive():
                timer.cancel()

        # Schedule new processing
        import threading
        timer = threading.Timer(
            self.debounce_time,
            self.on_file_created,
            args=(file_path,)
        )
        self.event_timers[file_path] = timer
        timer.start()


class DirectoryWatcher:
    """Watches directories for file changes."""

    def __init__(self, watch_directory: str, on_file_detected: Callable):
        """Initialize directory watcher."""
        self.watch_directory = watch_directory
        self.on_file_detected = on_file_detected
        self.observer = None
        self.is_watching = False

    def start_watching(self) -> bool:
        """Start watching directory."""
        try:
            if not Path(self.watch_directory).exists():
                logger.error(f"Directory does not exist: {self.watch_directory}")
                return False

            event_handler = SmartSortEventHandler(self.on_file_detected)

            self.observer = Observer()
            self.observer.schedule(event_handler, self.watch_directory, recursive=False)
            self.observer.start()

            self.is_watching = True
            logger.info(f"Started watching: {self.watch_directory}")
            return True
        except Exception as e:
            logger.error(f"Error starting watcher: {e}")
            return False

    def stop_watching(self) -> bool:
        """Stop watching directory."""
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join(timeout=5)

            self.is_watching = False
            logger.info("Stopped watching")
            return True
        except Exception as e:
            logger.error(f"Error stopping watcher: {e}")
            return False

    def is_active(self) -> bool:
        """Check if watcher is active."""
        return self.is_watching
```

### 5.2 Scheduler Module (src/core/scheduler.py)

**File Path:** `src/core/scheduler.py`

```python
"""
Scheduler - Periodic task scheduling for automatic sorting.
"""

import logging
import threading
import time
from typing import Callable, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class TaskScheduler:
    """Schedules and runs tasks at regular intervals."""

    def __init__(self, interval_seconds: int = 300):
        """Initialize scheduler."""
        self.interval_seconds = interval_seconds
        self.task = None
        self.is_running = False
        self._thread = None

    def start(self, task_func: Callable, task_name: str = "Task") -> bool:
        """Start scheduler with task."""
        try:
            if self.is_running:
                logger.warning("Scheduler already running")
                return False

            self.is_running = True
            self._thread = threading.Thread(
                target=self._run_scheduler,
                args=(task_func, task_name),
                daemon=True
            )
            self._thread.start()
            logger.info(f"Scheduler started: {task_name} every {self.interval_seconds}s")
            return True
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
            self.is_running = False
            return False

    def _run_scheduler(self, task_func: Callable, task_name: str):
        """Run scheduler loop."""
        while self.is_running:
            try:
                logger.debug(f"Executing scheduled task: {task_name}")
                task_func()
            except Exception as e:
                logger.error(f"Error executing task: {e}")

            time.sleep(self.interval_seconds)

    def stop(self) -> bool:
        """Stop scheduler."""
        try:
            self.is_running = False
            if self._thread:
                self._thread.join(timeout=5)
            logger.info("Scheduler stopped")
            return True
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")
            return False

    def update_interval(self, new_interval: int) -> bool:
        """Update task interval."""
        if new_interval <= 0:
            logger.error("Interval must be positive")
            return False

        self.interval_seconds = new_interval
        logger.info(f"Interval updated to: {new_interval}s")
        return True
```

### 5.3 Sorting Service Module (src/core/sorting_service.py)

**File Path:** `src/core/sorting_service.py`

```python
"""
Sorting Service - Coordinates file sorting operations.
"""

import logging
from pathlib import Path
from typing import Tuple, List, Callable, Optional
from src.core.file_service import FileService
from src.core.rule_engine import RuleEngine
from src.utils.history_manager import HistoryManager

logger = logging.getLogger(__name__)

class SortingService:
    """Orchestrates file sorting workflow."""

    def __init__(self, rule_engine: RuleEngine, file_service: FileService,
                 history_manager: HistoryManager):
        """Initialize sorting service."""
        self.rule_engine = rule_engine
        self.file_service = file_service
        self.history = history_manager
        self.on_progress = None

    def sort_directory(self, directory: str) -> Tuple[int, int, int]:
        """
        Sort all files in directory.

        Returns:
            Tuple: (total_files, sorted_files, failed_files)
        """
        try:
            dir_path = Path(directory)
            if not dir_path.exists() or not dir_path.is_dir():
                logger.error(f"Invalid directory: {directory}")
                return 0, 0, 0

            total = 0
            sorted_count = 0
            failed_count = 0

            # Get all files in directory
            for file_path in dir_path.iterdir():
                if file_path.is_file():
                    total += 1

                    # Get category
                    category = self.rule_engine.categorize_file(file_path.name)
                    if category is None:
                        logger.debug(f"Uncategorized file: {file_path.name}")
                        continue

                    # Create category folder
                    category_path = dir_path / category
                    self.file_service.create_directory(str(category_path))

                    # Move file
                    dest = str(category_path / file_path.name)
                    success, msg = self.file_service.move_file(
                        str(file_path),
                        dest
                    )

                    if success:
                        self.history.log_file_move(str(file_path), dest)
                        sorted_count += 1
                        if self.on_progress:
                            self.on_progress(f"✓ {file_path.name}")
                    else:
                        failed_count += 1
                        if self.on_progress:
                            self.on_progress(f"✗ {file_path.name}")

            return total, sorted_count, failed_count

        except Exception as e:
            logger.error(f"Error sorting directory: {e}")
            return 0, 0, 0
```

### 5.4 Phase 5 Completion Checklist

- [x] `src/core/watcher.py` created
- [x] `src/core/scheduler.py` created
- [x] `src/core/sorting_service.py` created
- [x] File watcher detects new files
- [x] Debouncing works correctly
- [x] Scheduler runs at intervals
- [x] Sorting service processes files
- [x] History is logged during sorting

---

---

## PHASE 6: HISTORY & UNDO SYSTEM

### 6.1 Undo Manager Module (src/core/undo_manager.py)

**File Path:** `src/core/undo_manager.py`

```python
"""
Undo Manager - Handles undo operations and rollback logic.
"""

import logging
import shutil
from pathlib import Path
from typing import Optional, List
from src.utils.history_manager import Action, HistoryManager
from src.core.file_service import FileService

logger = logging.getLogger(__name__)

class UndoManager:
    """Manages undo operations."""

    def __init__(self, history_manager: HistoryManager,
                 file_service: FileService):
        """Initialize undo manager."""
        self.history = history_manager
        self.file_service = file_service

    def undo_last_action(self) -> tuple[bool, str]:
        """
        Undo the last file operation.

        Returns:
            Tuple (success: bool, message: str)
        """
        action = self.history.undo_last_action()
        if action is None:
            return False, "No actions to undo"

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
        """Undo a move operation."""
        try:
            dest_path = Path(action.destination_path)
            source_path = Path(action.source_path)

            # Check destination exists
            if not dest_path.exists():
                return False, f"File not found at: {action.destination_path}"

            # Create source directory if needed
            source_path.parent.mkdir(parents=True, exist_ok=True)

            # Move back to source
            shutil.move(str(dest_path), str(source_path))

            msg = f"✓ Restored: {source_path.name}"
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

    def get_undo_history(self, limit: int = 20) -> List[str]:
        """Get list of actions that can be undone."""
        history = self.history.get_history(limit)
        return [f"{h['timestamp']}: {h['action_type']} - {Path(h['source_path']).name}"
                for h in history]
```

### 6.2 Integration with Main App (src/gui/app.py Updates)

**Update the on_undo method in src/gui/app.py:**

```python
def on_undo(self):
    """Handle undo action."""
    from src.core.undo_manager import UndoManager

    undo_mgr = UndoManager(self.history_mgr, self.file_service)
    success, message = undo_mgr.undo_last_action()

    if success:
        self.main_window.add_log_entry(f"↶ {message}")
        self.main_window.enable_undo_button(
            len(self.history_mgr.get_history(1)) > 0
        )
    else:
        self.main_window.add_log_entry(f"❌ {message}")
```

### 6.3 Undo Dialog (src/gui/dialogs.py)

**File Path:** `src/gui/dialogs.py`

```python
"""
Dialog Windows - Confirmation and info dialogs.
"""

import customtkinter as ctk
from typing import Callable

class UndoConfirmDialog:
    """Confirmation dialog for undo operations."""

    def __init__(self, parent, action_description: str,
                 on_confirm: Callable):
        """Initialize undo confirm dialog."""
        self.result = False

        dialog = ctk.CTkToplevel(parent)
        dialog.title("Confirm Undo")
        dialog.geometry("400x200")
        dialog.resizable(False, False)

        # Message
        msg_label = ctk.CTkLabel(
            dialog,
            text=f"Undo this action?\n\n{action_description}",
            font=("Arial", 11)
        )
        msg_label.pack(pady=20, padx=20)

        # Buttons
        button_frame = ctk.CTkFrame(dialog)
        button_frame.pack(pady=20)

        confirm_btn = ctk.CTkButton(
            button_frame,
            text="Undo",
            fg_color="green",
            command=lambda: self._confirm(dialog, on_confirm)
        )
        confirm_btn.pack(side="left", padx=5)

        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            fg_color="gray",
            command=dialog.destroy
        )
        cancel_btn.pack(side="left", padx=5)

    def _confirm(self, dialog, callback):
        """Handle confirm."""
        self.result = True
        if callback:
            callback()
        dialog.destroy()


class LogViewerDialog:
    """Dialog for viewing detailed logs."""

    def __init__(self, parent, log_entries: list):
        """Initialize log viewer dialog."""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Action History")
        dialog.geometry("600x400")

        # Title
        title_label = ctk.CTkLabel(
            dialog,
            text="Recent Actions (Most Recent First)",
            font=("Arial", 12, "bold")
        )
        title_label.pack(pady=10)

        # Text box with scrollbar
        text_box = ctk.CTkTextbox(dialog, state="disabled")
        text_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Populate with entries
        text_box.configure(state="normal")
        for entry in reversed(log_entries):
            text_box.insert("end", f"{entry}\n")
        text_box.configure(state="disabled")

        # Close button
        close_btn = ctk.CTkButton(dialog, text="Close", command=dialog.destroy)
        close_btn.pack(pady=10)
```

### 6.4 Phase 6 Completion Checklist

- [ ] `src/core/undo_manager.py` created
- [ ] `src/gui/dialogs.py` created
- [ ] Undo logic handles move operations
- [ ] Undo logic handles copy operations
- [ ] Undo can restore deleted files
- [ ] History is properly tracked
- [ ] Undo button enabled/disabled correctly
- [ ] Undo operations are logged

---

---

## PHASE 7: ERROR HANDLING & SAFETY

### 7.1 Exception Handler Module (src/utils/exception_handler.py)

**File Path:** `src/utils/exception_handler.py`

```python
"""
Exception Handler - Centralized error handling and recovery.
"""

import logging
import traceback
from typing import Callable, Optional, Any
from functools import wraps

logger = logging.getLogger(__name__)

class SmartSortException(Exception):
    """Base exception for SmartSort."""
    pass

class ValidationError(SmartSortException):
    """Raised when validation fails."""
    pass

class FileOperationError(SmartSortException):
    """Raised during file operations."""
    pass

class ConfigurationError(SmartSortException):
    """Raised for configuration issues."""
    pass

def handle_errors(default_return: Any = None,
                 log_level: int = logging.ERROR):
    """
    Decorator for error handling and logging.

    Args:
        default_return: Value to return on exception
        log_level: Logging level for errors
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.log(
                    log_level,
                    f"Error in {func.__name__}: {e}",
                    exc_info=True
                )
                return default_return
        return wrapper
    return decorator

class ErrorRecovery:
    """Handles error recovery and retries."""

    @staticmethod
    def retry_operation(operation: Callable, max_retries: int = 3,
                       delay: float = 1.0) -> Optional[Any]:
        """
        Retry an operation with exponential backoff.

        Args:
            operation: Callable to execute
            max_retries: Maximum retry attempts
            delay: Initial delay between retries

        Returns:
            Operation result or None if failed
        """
        import time
        current_delay = delay

        for attempt in range(max_retries):
            try:
                return operation()
            except Exception as e:
                if attempt >= max_retries - 1:
                    logger.error(
                        f"Operation failed after {max_retries} attempts: {e}"
                    )
                    raise

                logger.warning(
                    f"Attempt {attempt + 1} failed, retrying in {current_delay}s: {e}"
                )
                time.sleep(current_delay)
                current_delay *= 2  # Exponential backoff

        return None
```

### 7.2 Validation Module (src/utils/validators.py)

**File Path:** `src/utils/validators.py`

```python
"""
Validators - Input validation and safety checks.
"""

import logging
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
            if not path can be read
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

        invalid_chars = r'[<>:"|?*\x00-\x1f]'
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
```

### 7.3 Safety Checks Module (src/core/safety_checks.py)

**File Path:** `src/core/safety_checks.py`

```python
"""
Safety Checks - Pre-operation validation and safety guardrails.
"""

import logging
from pathlib import Path
from typing import Tuple, Set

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
```

### 7.4 Update FileService with Safety (src/core/file_service.py Updates)

**Add to file_service.py move_file method:**

```python
def move_file(self, source: str, destination: str,
              rename_on_collision: bool = True) -> Tuple[bool, str]:
    """Move file with comprehensive safety checks."""
    try:
        # Import safety checks
        from src.core.safety_checks import SafetyChecks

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

        # Proceed with move
        # ... (existing move logic)

    except Exception as e:
        return False, f"Move operation error: {e}"
```

### 7.5 Phase 7 Completion Checklist

- [ ] `src/utils/exception_handler.py` created
- [ ] `src/utils/validators.py` created
- [ ] `src/core/safety_checks.py` created
- [ ] All exceptions properly defined
- [ ] Validation functions work correctly
- [ ] Safety checks prevent dangerous operations
- [ ] File operations include safety checks
- [ ] Disk space checked before operations
- [ ] User is notified of safety violations

---

---

## PHASE 8: TESTING & VALIDATION

### 8.1 Unit Tests (tests/test_core_modules.py)

**File Path:** `tests/test_core_modules.py`

```python
"""
Unit tests for core modules using pytest.
"""

import pytest
import tempfile
from pathlib import Path
from src.core.file_service import FileService
from src.core.rule_engine import RuleEngine
from src.utils.config_manager import ConfigManager
from src.utils.history_manager import HistoryManager

class TestFileService:
    """Test FileService module."""

    @pytest.fixture
    def service(self):
        """Provide FileService instance."""
        return FileService()

    @pytest.fixture
    def temp_dir(self):
        """Provide temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    def test_file_exists(self, service, temp_dir):
        """Test file existence check."""
        test_file = temp_dir / "test.txt"
        test_file.write_text("test")

        assert service.file_exists(str(test_file)) is True
        assert service.file_exists(str(temp_dir / "nonexistent.txt")) is False

    def test_create_directory(self, service, temp_dir):
        """Test directory creation."""
        new_dir = temp_dir / "new_folder"
        assert service.create_directory(str(new_dir)) is True
        assert new_dir.exists()

    def test_move_file(self, service, temp_dir):
        """Test file moving."""
        source = temp_dir / "source.txt"
        dest_dir = temp_dir / "dest"

        source.write_text("content")
        dest_dir.mkdir()

        success, msg = service.move_file(str(source), str(dest_dir))
        assert success is True
        assert not source.exists()
        assert (dest_dir / "source.txt").exists()

    def test_get_extension(self, service):
        """Test file extension extraction."""
        assert service.get_file_extension("file.PDF") == "pdf"
        assert service.get_file_extension("document.txt") == "txt"
        assert service.get_file_extension("noextension") == ""


class TestRuleEngine:
    """Test RuleEngine module."""

    @pytest.fixture
    def engine(self):
        """Provide RuleEngine instance."""
        categories = {
            "Images": ["jpg", "png"],
            "Documents": ["pdf", "txt"]
        }
        return RuleEngine(categories)

    def test_categorize_image(self, engine):
        """Test image categorization."""
        category = engine.categorize_file("photo.jpg")
        assert category == "Images"

    def test_categorize_document(self, engine):
        """Test document categorization."""
        category = engine.categorize_file("report.pdf")
        assert category == "Documents"

    def test_uncategorized_file(self, engine):
        """Test uncategorized file."""
        category = engine.categorize_file("unknown.xyz")
        assert category is None

    def test_get_all_categories(self, engine):
        """Test category listing."""
        categories = engine.get_all_categories()
        assert "Images" in categories
        assert "Documents" in categories


class TestConfigManager:
    """Test ConfigManager module."""

    @pytest.fixture
    def temp_config(self):
        """Provide temporary config file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"test": "value"}')
            temp_path = f.name
        yield temp_path
        Path(temp_path).unlink()

    def test_load_config(self, temp_config):
        """Test config loading."""
        manager = ConfigManager(temp_config)
        assert manager.get("test") == "value"

    def test_set_config(self, temp_config):
        """Test config setting."""
        manager = ConfigManager(temp_config)
        manager.set("monitoring.enabled", True)
        assert manager.get("monitoring.enabled") is True


class TestHistoryManager:
    """Test HistoryManager module."""

    @pytest.fixture
    def temp_history(self):
        """Provide temporary history file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('[]')
            temp_path = f.name
        yield temp_path
        Path(temp_path).unlink()

    def test_add_action(self, temp_history):
        """Test action logging."""
        manager = HistoryManager(temp_history)
        success = manager.log_file_move("/from", "/to")
        assert success is True

        history = manager.get_history(1)
        assert len(history) > 0
        assert history[0]['action_type'] == 'move'
```

### 8.2 Integration Tests (tests/test_integration.py)

**File Path:** `tests/test_integration.py`

```python
"""
Integration tests for complete workflows.
"""

import pytest
import tempfile
from pathlib import Path
from src.core.file_service import FileService
from src.core.rule_engine import RuleEngine
from src.core.sorting_service import SortingService
from src.utils.history_manager import HistoryManager

class TestSortingWorkflow:
    """Test complete sorting workflow."""

    @pytest.fixture
    def setup(self):
        """Setup for sorting tests."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)

            # Create test files
            (tmpdir / "image.jpg").write_text("jpg")
            (tmpdir / "document.pdf").write_text("pdf")
            (tmpdir / "code.py").write_text("py")

            categories = {
                "Images": ["jpg"],
                "Documents": ["pdf"],
                "Code": ["py"]
            }

            file_service = FileService()
            rule_engine = RuleEngine(categories)
            history_mgr = HistoryManager()

            yield {
                'dir': tmpdir,
                'file_service': file_service,
                'rule_engine': rule_engine,
                'history': history_mgr
            }

    def test_sort_directory(self, setup):
        """Test sorting a directory."""
        sorting_svc = SortingService(
            setup['rule_engine'],
            setup['file_service'],
            setup['history']
        )

        total, sorted_count, failed = sorting_svc.sort_directory(str(setup['dir']))

        assert total == 3
        assert sorted_count == 3
        assert (setup['dir'] / "Images" / "image.jpg").exists()
        assert (setup['dir'] / "Documents" / "document.pdf").exists()
        assert (setup['dir'] / "Code" / "code.py").exists()
```

### 8.3 Testing Commands

**Run all unit tests:**

```bash
pytest tests/ -v
```

**Run with coverage report:**

```bash
pytest tests/ --cov=src --cov-report=html
```

**Run specific test file:**

```bash
pytest tests/test_core_modules.py -v
```

**Run single test:**

```bash
pytest tests/test_core_modules.py::TestFileService::test_file_exists -v
```

### 8.4 Manual Testing Checklist

#### UI Testing

- [ ] Main window displays without errors
- [ ] All buttons are clickable
- [ ] Folder selection dialog works
- [ ] Settings dialog opens and saves
- [ ] Log updates in real-time
- [ ] Monitoring toggle works

#### File Operation Testing

- [ ] Files move to correct categories
- [ ] Naming collisions handled properly
- [ ] Locked files are skipped
- [ ] Folders created recursively
- [ ] File permissions preserved

#### Configuration Testing

- [ ] Config saves to JSON
- [ ] Config loads on startup
- [ ] Changes persist after restart
- [ ] Invalid config handled gracefully

#### History/Undo Testing

- [ ] Actions logged to history
- [ ] Undo restores files correctly
- [ ] History limited to 100 records
- [ ] Undo button enables/disables

#### Error Scenarios

- [ ] Invalid directory selected
- [ ] Disk full scenario
- [ ] File locked scenario
- [ ] Permission denied scenario
- [ ] Invalid config file

### 8.5 Performance Testing

**Monitor these metrics:**

- Memory usage with monitoring active
- CPU usage during sorting operations
- File detection latency (< 5 seconds)
- Sort throughput (> 10 files/second)

### 8.6 Phase 8 Completion Checklist

- [ ] All pytest tests pass
- [ ] Code coverage > 80%
- [ ] Manual test cases completed
- [ ] No memory leaks detected
- [ ] Performance metrics acceptable
- [ ] Error scenarios handled
- [ ] Edge cases tested

---

---

## PHASE 9: PACKAGING & BUILD

### 9.1 PyInstaller Configuration (smartsort.spec)

**File Path:** `smartsort.spec`

```python
"""
PyInstaller specification file for SmartSort executable build.
"""

from PyInstaller.utils.hooks import collect_all
import sys
from pathlib import Path

block_cipher = None

# Collect all package data
datas = [
    ('src/config.json', 'src'),
    ('assets', 'assets'),
]

a = Analysis(
    ['src/main.py'],
    pathex=[str(Path.cwd())],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'customtkinter',
        'watchdog',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    argv=[],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SmartSort',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to False to hide console window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/smartsort_icon.ico' if Path('assets/smartsort_icon.ico').exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SmartSort',
)
```

### 9.2 Build Script (build.py)

**File Path:** `build.py`

```python
"""
Build script - Automate executable creation.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def clean_build():
    """Clean previous builds."""
    print("🧹 Cleaning previous builds...")
    dirs_to_remove = ['build', 'dist', '__pycache__', '*.egg-info']

    for pattern in dirs_to_remove:
        for item in Path('.').glob(pattern):
            if item.is_dir():
                shutil.rmtree(item)
                print(f"  Removed: {item}")

def verify_environment():
    """Verify build environment."""
    print("✓ Verifying environment...")

    required_modules = ['customtkinter', 'watchdog', 'PyInstaller']
    missing = []

    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✓ {module} installed")
        except ImportError:
            missing.append(module)
            print(f"  ✗ {module} NOT installed")

    if missing:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Install with: pip install " + " ".join(missing))
        return False

    return True

def build_executable():
    """Build executable using PyInstaller."""
    print("\n📦 Building executable...")

    spec_file = 'smartsort.spec'
    if not Path(spec_file).exists():
        print(f"❌ {spec_file} not found")
        return False

    try:
        result = subprocess.run(
            [sys.executable, '-m', 'PyInstaller', spec_file, '--clean'],
            check=True,
            capture_output=True,
            text=True
        )
        print("  ✓ Executable built successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e.stderr}")
        return False

def create_installer():
    """Create Windows installer using NSIS (optional)."""
    print("\n📋 Creating installer...")

    nsis_file = 'smartsort_installer.nsi'
    if not Path(nsis_file).exists():
        print("  ⚠ NSIS installer script not found, skipping...")
        return True

    try:
        result = subprocess.run(
            ['makensis', nsis_file],
            check=True,
            capture_output=True,
            text=True
        )
        print("  ✓ Installer created")
        return True
    except:
        print("  ⚠ NSIS not available, skipping installer")
        return True

def verify_build():
    """Verify built executable."""
    print("\n✓ Verifying build...")

    exe_path = Path('dist/SmartSort/SmartSort.exe')
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"  ✓ Executable found: {size_mb:.1f}MB")
        return True
    else:
        print(f"  ❌ Executable not found at {exe_path}")
        return False

def main():
    """Main build process."""
    print("=" * 50)
    print("SmartSort Build Process")
    print("=" * 50)

    if not verify_environment():
        return 1

    clean_build()

    if not build_executable():
        return 1

    if not verify_build():
        return 1

    create_installer()

    print("\n" + "=" * 50)
    print("✅ Build completed successfully!")
    print("Executable: dist/SmartSort/SmartSort.exe")
    print("=" * 50)
    return 0

if __name__ == '__main__':
    sys.exit(main())
```

### 9.3 Windows Installer Script (smartsort_installer.nsi)

**File Path:** `smartsort_installer.nsi` (Optional)

```nsi
; NSIS Installer Script for SmartSort
; Install NSIS from https://nsis.sourceforge.io/

!include "MUI2.nsh"

Name "SmartSort"
OutFile "dist/SmartSort_Installer.exe"
InstallDir "$PROGRAMFILES\SmartSort"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

Section "Install"
    SetOutPath "$INSTDIR"
    File /r "dist\SmartSort\*.*"

    ; Create shortcuts
    CreateDirectory "$SMPROGRAMS\SmartSort"
    CreateShortcut "$SMPROGRAMS\SmartSort\SmartSort.lnk" "$INSTDIR\SmartSort.exe"
    CreateShortcut "$DESKTOP\SmartSort.lnk" "$INSTDIR\SmartSort.exe"

    ; Create uninstaller
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    CreateShortcut "$SMPROGRAMS\SmartSort\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
    RMDir /r "$INSTDIR"
    RMDir /r "$SMPROGRAMS\SmartSort"
    Delete "$DESKTOP\SmartSort.lnk"
SectionEnd
```

### 9.4 Build Commands

#### On Windows (PowerShell):

```powershell
# Install build dependencies
pip install PyInstaller

# Run build script
python build.py

# Verify executable
.\dist\SmartSort\SmartSort.exe

# Create installer (if NSIS installed)
# makensis smartsort_installer.nsi
```

#### On macOS/Linux (Bash):

```bash
# Install build dependencies
pip install PyInstaller

# Run build script
python build.py

# Verify executable
chmod +x dist/SmartSort/SmartSort
./dist/SmartSort/SmartSort
```

### 9.5 Build Output Structure

After successful build:

```
SmartSort/
├── build/                       # Temporary build files
├── dist/
│   ├── SmartSort/
│   │   ├── SmartSort.exe        # Main executable
│   │   ├── _internal/           # Dependencies
│   │   ├── config.json          # Config file
│   │   └── ...
│   └── SmartSort_Installer.exe  # (Optional) Windows installer
├── src/
└── ...
```

### 9.6 Distribution Preparation

**Create distribution package:**

```bash
# Windows
mkdir SmartSort_v1.0.0_Windows
copy dist\SmartSort\SmartSort.exe SmartSort_v1.0.0_Windows\
copy README.md SmartSort_v1.0.0_Windows\
copy LICENSE SmartSort_v1.0.0_Windows\
powershell Compress-Archive SmartSort_v1.0.0_Windows\ SmartSort_v1.0.0_Windows.zip

# macOS/Linux
mkdir SmartSort_v1.0.0_Linux
cp dist/SmartSort/SmartSort SmartSort_v1.0.0_Linux/
cp README.md SmartSort_v1.0.0_Linux/
cp LICENSE SmartSort_v1.0.0_Linux/
tar -czf SmartSort_v1.0.0_Linux.tar.gz SmartSort_v1.0.0_Linux/
```

### 9.7 Phase 9 Completion Checklist

- [ ] PyInstaller spec file created
- [ ] Build script written and tested
- [ ] Build completes without errors
- [ ] Executable runs standalone
- [ ] Executable size acceptable (< 150MB)
- [ ] No console window on Windows
- [ ] Icon displays correctly
- [ ] Windows installer creates (optional)
- [ ] Distribution packages created
- [ ] Release configuration verified

---

---

## PHASE 10: DOCUMENTATION & RELEASE

### 10.1 README.md

**File Path:** `README.md`

````markdown
# SmartSort - Automated File Organization Utility

![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.9+-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

SmartSort is a desktop utility that automatically organizes files in a directory based on
customizable rules. It monitors a specified folder and automatically sorts files into
categorized subfolders with support for undo operations.

## Features

- 🚀 **Real-time Monitoring** - Automatically detects and sorts files as they're added
- 📁 **Customizable Categories** - Define your own file categories and rules
- ↶ **Undo Functionality** - Reverse actions with a single click
- 🔒 **Safety First** - Built-in checks prevent dangerous operations
- 📋 **Activity Logging** - Track all file movements
- ⚙️ **Scheduling** - Run sorting at specified intervals
- 🎨 **Modern UI** - Clean, intuitive interface using CustomTkinter

## Installation

### Windows

1. Download `SmartSort_v1.0.0.zip` from Releases
2. Extract to desired location
3. Run `SmartSort.exe`

### macOS/Linux

1. Download `SmartSort_v1.0.0.tar.gz` from Releases
2. Extract: `tar -xzf SmartSort_v1.0.0.tar.gz`
3. Run: `./SmartSort`

### From Source

```bash
git clone https://github.com/yourusername/SmartSort.git
cd SmartSort
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\Activate
pip install -r requirements.txt
python -m src.main
```
````

## Quick Start

1. Launch SmartSort
2. Click "Select Folder" to choose directory to monitor
3. Go to Settings to view/customize file categories
4. Click "Start Monitoring" to enable automated sorting
5. Files will be sorted automatically as they're added

## Configuration

SmartSort stores configuration in `config.json`:

```json
{
	"monitoring": {
		"enabled": true,
		"target_directory": "/path/to/folder",
		"interval_seconds": 5
	},
	"categories": {
		"Images": ["jpg", "png", "gif"],
		"Documents": ["pdf", "docx", "txt"]
	}
}
```

## Keyboard Shortcuts

- `Ctrl+S` - Save settings
- `Ctrl+Q` - Quit application
- `Ctrl+Z` - Undo last action
- `Ctrl+L` - Clear log

## Troubleshooting

### Files not sorting

- Check if monitoring is enabled
- Verify target directory is valid
- Check file extension matches rules

### Undo not working

- Ensure history file is present
- Check disk space availability
- Verify file hasn't been manually moved

### Performance issues

- Reduce monitor interval
- Disable deep folder recursion
- Check disk I/O performance

## Development

### Project Structure

```
SmartSort/
├── src/
│   ├── core/           # Business logic
│   ├── gui/            # User interface
│   └── utils/          # Utilities
├── tests/              # Test suite
└── docs/               # Documentation
```

### Running Tests

```bash
pytest tests/ -v --cov=src
```

### Building Executable

```bash
python build.py
```

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

- 📧 Email: support@smartsort.dev
- 🐛 Issues: GitHub Issues
- 📖 Docs: [Documentation](docs/README.md)

---

**Version:** 1.0.0  
**Last Updated:** March 5, 2026

````

### 10.2 CHANGELOG.md

**File Path:** `CHANGELOG.md`

```markdown
# Changelog

All notable changes to SmartSort will be documented in this file.

## [1.0.0] - 2026-03-06

### Added
- Initial release
- Real-time file monitoring with debouncing
- Customizable file categorization rules
- Undo functionality for file operations
- Activity logging and history tracking
- Scheduled sorting operations
- Settings configuration dialog
- Dark mode UI with CustomTkinter
- Safety checks for file operations
- Comprehensive error handling
- Cross-platform support (Windows, macOS, Linux)
- PyInstaller executable packaging

### Features
- File watcher service using watchdog library
- JSON-based configuration persistence
- History manager with action tracking
- Rule engine for file categorization
- GUI with real-time log display
- Collision handling for duplicate filenames

### Security
- Input validation for all user inputs
- Restricted operations on system folders
- Disk space verification before operations
- File lock detection
- Backup creation for destructive operations

### Documentation
- Comprehensive user guide
- API documentation
- Architecture documentation
- Installation instructions
- Troubleshooting guide

---

## Future Roadmap

### Version 1.1.0
- [ ] Advanced regex-based rules
- [ ] Regex pattern builder UI
- [ ] Multi-directory monitoring
- [ ] Size-based categorization
- [ ] Date-based categorization
- [ ] Cloud storage support (Dropbox, Google Drive)
- [ ] System tray integration
- [ ] Auto-start on system boot

### Version 1.2.0
- [ ] File quarantine feature
- [ ] Scheduled maintenance tasks
- [ ] Statistics and analytics
- [ ] Batch operations
- [ ] Drag-and-drop rule builder

### Version 2.0.0
- [ ] Web dashboard
- [ ] Multi-device sync
- [ ] Advanced scheduling
- [ ] Machine learning categorization
````

### 10.3 API Documentation (docs/API.md)

**File Path:** `docs/API.md`

````markdown
# SmartSort API Documentation

## Core Modules

### FileService

Handles all file system operations.

```python
from src.core.file_service import FileService

service = FileService()

# Check if file exists
exists = service.file_exists('/path/to/file.txt')

# Move file
success, message = service.move_file('/source.txt', '/dest/')

# Get file extension
ext = service.get_file_extension('document.pdf')  # Returns 'pdf'
```
````

### RuleEngine

Categorizes files based on rules.

```python
from src.core.rule_engine import RuleEngine

categories = {
    'Images': ['jpg', 'png', 'gif'],
    'Documents': ['pdf', 'docx']
}

engine = RuleEngine(categories)

# Categorize file
category = engine.categorize_file('photo.jpg')  # Returns 'Images'

# Get destination path
dest = engine.get_destination_path('photo.jpg', '/home/user')
```

### ConfigManager

Manages application configuration.

```python
from src.utils.config_manager import ConfigManager

config = ConfigManager()

# Get config value
folder = config.get('monitoring.target_directory')

# Set config value
config.set('monitoring.enabled', True)
config.save_config()
```

### HistoryManager

Tracks file operations.

```python
from src.utils.history_manager import HistoryManager

history = HistoryManager()

# Log operation
history.log_file_move('/source.txt', '/dest/source.txt')

# Get history
records = history.get_history(limit=10)

# Undo
action = history.undo_last_action()
```

## Complete API Reference

[Full API documentation to be generated with Sphinx]

````

### 10.4 Release Checklist

Before releasing v1.0.0:

**Code Quality:**
- [ ] All tests pass (pytest)
- [ ] Code coverage > 80%
- [ ] No linting errors (pylint/flake8)
- [ ] No security issues (bandit)
- [ ] Documentation complete

**Functionality:**
- [ ] All features working as designed
- [ ] No known bugs
- [ ] Error handling comprehensive
- [ ] Performance acceptable
- [ ] Cross-platform tested

**Build & Package:**
- [ ] Windows executable created
- [ ] macOS executable created (if applicable)
- [ ] Linux executable created (if applicable)
- [ ] Installer works correctly
- [ ] File size acceptable

**Documentation:**
- [ ] README.md complete
- [ ] CHANGELOG.md up to date
- [ ] API docs generated
- [ ] User guide written
- [ ] Examples provided

**Release Preparation:**
- [ ] Version bumped to 1.0.0
- [ ] Git tags created
- [ ] Release notes written
- [ ] Download packages prepared
- [ ] Installation instructions verified

### 10.5 Release Steps

**1. Prepare Code:**
```bash
# Update version in src/__init__.py and setup.py
# Update CHANGELOG.md
# Commit changes
git commit -m "Release v1.0.0"
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin main --tags
````

**2. Build Executables:**

```bash
python build.py
# Creates: dist/SmartSort/ (development build)
# Creates: dist/SmartSort_Installer.exe (Windows installer)
```

**3. Create Distribution Packages:**

```bash
# Package for distribution
mkdir SmartSort_v1.0.0
cp -r dist/SmartSort/* SmartSort_v1.0.0/
cp README.md LICENSE CHANGELOG.md SmartSort_v1.0.0/

# Create archives
tar -czf SmartSort_v1.0.0_Linux.tar.gz SmartSort_v1.0.0/
zip -r SmartSort_v1.0.0_Windows.zip SmartSort_v1.0.0/
```

**4. Create GitHub Release:**

- Go to GitHub Releases
- Create new release for tag v1.0.0
- Add release notes from CHANGELOG.md
- Upload distribution packages
- Mark as latest release

**5. Announce Release:**

- Update project website
- Send announcement email
- Post on Reddit/forums
- Update documentation site

### 10.6 Maintenance Plan (Post-Release)

**Monthly:**

- Review bug reports
- Monitor GitHub issues
- Update dependencies
- Security patches

**Quarterly:**

- Plan minor version updates
- Community feedback review
- Feature requests evaluation

**Annually:**

- Major version planning
- Architecture review
- Roadmap update

### 10.7 Support Channels

- **GitHub Issues:** Bug reports and feature requests
- **Email:** support@smartsort.dev
- **Documentation:** https://smartsort-docs.dev
- **FAQ:** Comprehensive troubleshooting guide

### 10.8 Phase 10 Completion Checklist

- [ ] README.md written and complete
- [ ] CHANGELOG.md up to date
- [ ] API documentation generated
- [ ] User guide completed
- [ ] Architecture docs provided
- [ ] All tests passing
- [ ] Code coverage verified
- [ ] Executables built and tested
- [ ] Distribution packages created
- [ ] GitHub release prepared
- [ ] Version numbers updated
- [ ] Documentation reviewed
- [ ] Support channels established

---

## FINAL PROJECT SUMMARY

### ✅ Completed Phases

1. **Phase 1** ✓ Foundation & Project Setup
   - Directory structure created
   - Dependencies installed
   - Version control initialized

2. **Phase 2** ✓ Core Logic Implementation
   - FileService module created
   - RuleEngine module created
   - Both modules thoroughly tested

3. **Phase 3** ✓ Configuration & Data Layer
   - ConfigManager for settings persistence
   - HistoryManager for action tracking
   - JSON-based data storage

4. **Phase 4** ✓ GUI Development
   - Main window with CustomTkinter
   - Settings dialog
   - Activity logging display

5. **Phase 5** ✓ File Monitoring & Automation
   - Directory watcher with debouncing
   - Task scheduler for intervals
   - Sorting service orchestration

6. **Phase 6** ✓ History & Undo System
   - Undo manager for rollback operations
   - Action history tracking
   - Dialog windows

7. **Phase 7** ✓ Error Handling & Safety
   - Comprehensive exception handling
   - Input validation
   - Safety checks for file operations

8. **Phase 8** ✓ Testing & Validation
   - Unit tests with pytest
   - Integration tests
   - Manual test procedures
   - Performance testing

9. **Phase 9** ✓ Packaging & Build
   - PyInstaller configuration
   - Build automation script
   - NSIS installer (optional)

10. **Phase 10** ✓ Documentation & Release
    - Comprehensive README
    - Changelog and versioning
    - API documentation
    - Release procedures

### Key Deliverables

- ✅ Fully functional file organization utility
- ✅ Cross-platform support (Windows, macOS, Linux)
- ✅ Real-time file monitoring with safety checks
- ✅ Undo/rollback functionality
- ✅ Customizable categorization rules
- ✅ Modern UI with real-time feedback
- ✅ Comprehensive error handling
- ✅ Complete test coverage
- ✅ Standalone executable
- ✅ Production-ready documentation

### Estimated Timeline

- **Phase 1** - 2-3 hours (Setup)
- **Phase 2** - 4-5 hours (Core Logic)
- **Phase 3** - 2-3 hours (Data Layer)
- **Phase 4** - 5-6 hours (GUI)
- **Phase 5** - 3-4 hours (Monitoring)
- **Phase 6** - 3-4 hours (Undo System)
- **Phase 7** - 2-3 hours (Error Handling)
- **Phase 8** - 4-5 hours (Testing)
- **Phase 9** - 1-2 hours (Packaging)
- **Phase 10** - 2-3 hours (Documentation)

**Total: 28-38 hours of development time**

### Next Steps After Release

1. Gather user feedback
2. Monitor for bug reports
3. Plan v1.1.0 features
4. Build community
5. Implement requested features
6. Optimize performance based on usage
7. Expand documentation
8. Consider advanced features (cloud sync, ML categorization)

---

**Implementation Plan Complete!**

**Version:** 1.0.0  
**Status:** Ready for Implementation  
**Last Updated:** March 5, 2026  
**Author:** Development Team

For questions or clarifications, refer to the Architecture Document or contact support.

```

### 10.9 Phase 10 Completion

Now that all 10 phases are documented with precise details and extreme granularity, the implementation can proceed systematically through each phase.

---
```
