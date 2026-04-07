import os
import sys
from pathlib import Path

# App Metadata
APP_NAME = "SmartSort"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Shaheer Ahmed"
APP_DESCRIPTION = "Automated File Organization Utility"

# Directory Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
CONFIG_DIR = PROJECT_ROOT / "config"
ASSETS_DIR = PROJECT_ROOT / "assets"


def user_data_dir() -> Path:
    """Per-user writable app data (never the install or project directory).

    Avoids permission errors when the app lives under Program Files or other
    protected locations. Same path is used for dev and packaged builds.
    """
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA")
        if not base:
            base = str(Path.home() / "AppData" / "Local")
        return Path(base) / APP_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME
    xdg = os.environ.get("XDG_DATA_HOME")
    if xdg:
        return Path(xdg) / APP_NAME
    return Path.home() / ".local" / "share" / APP_NAME


def log_directory() -> Path:
    """Directory for log files."""
    return user_data_dir() / "logs"


def bundled_path(*parts: str) -> Path:
    """Return a resource path that works in source and PyInstaller builds."""
    if getattr(sys, "frozen", False):
        base_path = Path(getattr(sys, "_MEIPASS", ""))
        return base_path.joinpath(*parts)
    return PROJECT_ROOT.joinpath(*parts)

# File Categories
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"],
    "Documents": [".pdf", ".docx", ".txt", ".xlsx", ".pptx"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Video": [".mp4", ".avi", ".mkv", ".mov"],
    "Archives": [".zip", ".rar", ".tar", ".gz"],
    "Executables": [".exe", ".msi", ".bat", ".sh"],
}

# Configuration Files
DEFAULT_CONFIG_FILE = "config.json"
HISTORY_FILE = "history.json"

# File Operations
RENAME_COLLISION_SEPARATOR = "_"
FILE_STABILIZATION_TIME = 1  # seconds (wait before processing a file)

# UI Settings
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 600
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 500

# Other Settings
MAX_HISTORY_RECORDS = 100
