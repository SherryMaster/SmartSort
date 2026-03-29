"""
SmartSort - Main Entry Point
Initializes and runs the application.
"""

import sys
import logging
from pathlib import Path

# Add src to sys.path for easier imports
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import setup_logging
from utils.constants import APP_NAME, APP_VERSION
from utils.exception_handler import setup_global_exception_handlers
from gui.app import SmartSortApp

logger = logging.getLogger(__name__)

def initialize_application():
    """Perform any necessary initialization before running the app."""
    logger.info(f"Initializing {APP_NAME} v{APP_VERSION}")
    setup_global_exception_handlers()

def run_app():
    """Start the main application loop."""
    logger.info("Starting application")
    app = SmartSortApp()
    app.run()

def main():
    """Main function to set up logging, initialize, and run the app."""
    setup_logging()
    initialize_application()
    run_app()

if __name__ == "__main__":
    main()