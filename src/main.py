"""
SmartSort - Main Entry Point
Initializes and runs the application.
"""

import sys
import logging
import shutil
from pathlib import Path
import ctypes

# Add src to sys.path for easier imports
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import setup_logging
from utils.constants import APP_NAME, APP_VERSION
from utils.exception_handler import setup_global_exception_handlers
from gui.app import SmartSortApp

logger = logging.getLogger(__name__)


def ensure_frozen_user_data() -> None:
    """Create user data dir and seed config when running as a PyInstaller bundle."""
    if not getattr(sys, "frozen", False):
        return
    from utils.constants import user_data_dir

    ud = user_data_dir()
    ud.mkdir(parents=True, exist_ok=True)
    cfg_dst = ud / "config.json"
    if cfg_dst.exists():
        return
    bundled = Path(getattr(sys, "_MEIPASS", "")) / "default_config.json"
    if bundled.exists():
        shutil.copy2(bundled, cfg_dst)


def initialize_application():
    """Perform any necessary initialization before running the app."""
    if sys.platform.startswith("win"):
        # Give the process a stable Windows identity so taskbar icon/grouping follows SmartSort.
        app_id = "SmartSort.Desktop.1"
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)

    logger.info(f"Initializing {APP_NAME} v{APP_VERSION}")
    setup_global_exception_handlers()

def run_app():
    """Start the main application loop."""
    logger.info("Starting application")
    app = SmartSortApp()
    app.run()

def main():
    """Main function to set up logging, initialize, and run the app."""
    ensure_frozen_user_data()
    setup_logging()
    initialize_application()
    run_app()

if __name__ == "__main__":
    main()