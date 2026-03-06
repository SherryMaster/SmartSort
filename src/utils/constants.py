from pathlib import Path

# App Metadata
APP_NAME = "SmartSort"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Shaheer Ahmed"
APP_DESCRIPTION = "Automated File Organization Utility"

# Directory Paths
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
CONFIG_DIR = PROJECT_ROOT / "config"
LOG_DIR = PROJECT_ROOT / "logs"
ASSETS_DIR = PROJECT_ROOT / "assets"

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
DEFAULT_MONITORING_INTERVAL = 5  # in seconds