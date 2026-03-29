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
from utils.history_manager import HistoryManager
from utils.exception_handler import handle_errors, ConfigurationError
from core.rule_engine import RuleEngine
from core.file_service import FileService

logger = logging.getLogger(__name__)

class SmartSortApp:
    """Main application controller for SmartSort."""
    
    def __init__(self):
        """Initialize the application components."""
        self.config_mgr = ConfigManager()
        self.history_mgr = HistoryManager()
        self.file_service = FileService()
        self.rule_engine = RuleEngine(self.config_mgr.get("categories", {}))
        
        self.main_window = MainWindow()
        
        self._connect_signals()
    
    def _connect_signals(self):
        """Connect GUI signals to application logic."""
        self.main_window.on_select_folder = self.on_select_folder
        self.main_window.on_start_monitoring = self.on_start_monitoring
        self.main_window.on_stop_monitoring = self.on_stop_monitoring
        self.main_window.on_run_now = self.on_run_now
        self.main_window.on_settings = self.on_settings
        self.main_window.on_undo = self.on_undo
    
    def on_select_folder(self):
        """Handle folder selection."""
        folder = filedialog.askdirectory(title="Select Folder to Monitor")
        if folder:
            self.config_mgr.set("monitoring.target_directory", folder)
            self.config_mgr.save_config()
            self.main_window.set_folder_path(folder)
            self.main_window.add_log_entry(f"Folder selected: {folder}")
            logger.info(f"Folder selected: {folder}")
    
    @handle_errors()
    def on_start_monitoring(self):
        """Handle starting the monitoring process."""
        folder = self.config_mgr.get("monitoring.target_directory", "")
        if not folder:
            self.main_window.add_log_entry("❌ Please select a folder first.")
            logger.warning("Start monitoring failed: No folder selected.")
            return
        
        self.config_mgr.set("monitoring.enabled", True)
        self.config_mgr.save_config()
        self.main_window.add_log_entry("📁 Monitoring started...")
        logger.info("Monitoring started.")
    
    @handle_errors()
    def on_stop_monitoring(self):
        """Handle stopping the monitoring process."""
        self.config_mgr.set("monitoring.enabled", False)
        self.config_mgr.save_config()
        self.main_window.add_log_entry("🛑 Monitoring stopped.")
        logger.info("Monitoring stopped.")
    
    @handle_errors()
    def on_run_now(self):
        """Handle running the sorting process immediately."""
        folder = self.config_mgr.get("monitoring.target_directory", "")
        if not folder:
            self.main_window.add_log_entry("❌ Please select a folder first.")
            logger.warning("Run now failed: No folder selected.")
            return
        
        self.main_window.add_log_entry("⚡ Running sorting process...")
        logger.info("Running sorting process...")
    
    @handle_errors()
    def on_settings(self):
        """Handle opening the settings dialog."""
        current_config = self.config_mgr.config
        SettingsDialog(self.main_window.window, current_config, self._on_settings_saved)
    
    def _on_settings_saved(self, new_config):
        """Handle saving settings from the dialog."""
        try:
            self.config_mgr.config = new_config
            if not self.config_mgr.save_config():
                raise ConfigurationError("Failed to persist updated settings")
            self.main_window.add_log_entry("✅ Settings saved.")
        except ConfigurationError as e:
            self.main_window.add_log_entry(f"❌ Error saving settings: {str(e)}")
            logger.error(f"Error saving settings: {str(e)}")
    
    @handle_errors()
    def on_undo(self):
        """Handle undoing the last sorting action."""
        from src.core.undo_manager import UndoManager

        undo_mgr = UndoManager(self.history_mgr, self.file_service)
        success, message = undo_mgr.undo_last_action()
        
        if success:
            self.main_window.add_log_entry(f"↩️ Undid action: {message}")
        else:
            self.main_window.add_log_entry("❌ No actions to undo.")
    
    def run(self):
        """Start the application."""
        last_folder = self.config_mgr.get("monitoring.target_directory", "")
        if last_folder:
            self.main_window.set_folder_path(last_folder)

        self.main_window.add_log_entry("🚀 SmartSort started")
        self.main_window.run()

if __name__ == "__main__":
    app = SmartSortApp()
    app.run()