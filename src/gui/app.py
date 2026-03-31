"""
Application Controller - Integrates GUI with business logic.
"""

import logging
import sys
import tkinter.filedialog as filedialog
from pathlib import Path

if __package__ in (None, ""):
    # Allow running this file directly: python src/gui/app.py
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gui.main_window import MainWindow
from gui.settings_dialog import SettingsDialog
from utils.config_manager import ConfigManager
from utils.exception_handler import handle_errors
from utils.history_manager import HistoryManager
from core.application_controller import ApplicationController
from core.rule_engine import RuleEngine
from core.file_service import FileService
from core.sorting_service import SortingService
from core.undo_manager import UndoManager

logger = logging.getLogger(__name__)

class SmartSortApp:
    """Main application controller for SmartSort."""
    
    def __init__(self):
        """Initialize the application components."""
        self.config_mgr = ConfigManager()
        self.history_mgr = HistoryManager()
        self.file_service = FileService()
        self.rule_engine = RuleEngine(
            default_categories=self.config_mgr.get("categories", {}),
            custom_rules=self.config_mgr.get("custom_rules", []),
        )

        self.sorting_service = SortingService(
            rule_engine=self.rule_engine,
            file_service=self.file_service,
            history_manager=self.history_mgr,
        )
        self.undo_mgr = UndoManager(self.history_mgr, self.file_service)

        self.main_window = MainWindow()

        self.controller = ApplicationController(
            view=self.main_window,
            config_manager=self.config_mgr,
            sorting_service=self.sorting_service,
            undo_manager=self.undo_mgr,
        )

        self._connect_signals()
        self.main_window.exit_btn.configure(command=self._on_close)
        self.main_window.window.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _connect_signals(self):
        """Connect GUI signals to application logic."""
        self.controller.initialize()
        self.main_window.on_select_folder = self.on_select_folder
        self.main_window.on_settings = self.on_settings
    
    def on_select_folder(self):
        """Handle folder selection."""
        folder = filedialog.askdirectory(title="Select Folder to Monitor")
        if folder:
            self.controller.set_selected_folder(folder)
            logger.info(f"Folder selected: {folder}")
    
    @handle_errors()
    def on_settings(self):
        """Handle opening the settings dialog."""
        current_config = self.config_mgr.config
        SettingsDialog(self.main_window.window, current_config, self._on_settings_saved)
    
    def _on_settings_saved(self, new_config):
        """Handle saving settings from the dialog."""
        self.controller.apply_settings(new_config)

        self.rule_engine.reload(
            default_categories=self.config_mgr.get("categories", {}),
            custom_rules=self.config_mgr.get("custom_rules", []),
        )
    
    def _on_close(self):
        """Gracefully stop background workers before exiting."""
        self.controller.shutdown()
        self.main_window.window.destroy()
    
    def run(self):
        """Start the application."""
        self.main_window.run()

if __name__ == "__main__":
    app = SmartSortApp()
    app.run()