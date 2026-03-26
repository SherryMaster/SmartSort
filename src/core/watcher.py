"""
File Watcher - Real-time directory monitoring using watchdog.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional, Callable
from watchdog.observers import Observer, ObserverType
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

logger = logging.getLogger(__name__)

class SmartSortEventHandler(FileSystemEventHandler):
    """Custom event handler for SmartSort file monitoring."""
    
    def __init__(self, on_file_created: Callable, debounce_time: float = 2.0) -> None:
        super().__init__()
        self.on_file_created = on_file_created
        self.debounce_time = debounce_time
        self.event_timers = {}
        
    def on_created(self, event: FileModifiedEvent) -> None:
        """Handle file creation events with debouncing."""
        if event.is_directory:
            return
        
        logger.debug(f"File created: {event.src_path}")
        # Debounce: wait before processing
        self._schedule_processing(event)
    
    def on_modified(self, event: FileModifiedEvent) -> None:
        """Handle file modification events with debouncing."""
        if event.is_directory:
            return
        
        logger.debug(f"File modified: {event.src_path}")
        # Debounce: wait before processing
        self._schedule_processing(event)
    
    def _schedule_processing(self, event: FileModifiedEvent) -> None:
        """Schedule processing of the file event with debounce."""
        file_path = event.src_path
        
        if file_path in self.event_timers:
            timer = self.event_timers[file_path]
            if timer.is_alive():
                timer.cancel()
        
        import threading
        timer = threading.Timer(
            self.debounce_time,
            self.on_file_created,
            args=(file_path,)
        )
        self.event_timers[file_path] = timer
        timer.start()
        

class DirectoryWatcher:
    """Watches one directory for file changes."""
    
    def __init__(self, watch_directory: str, on_file_created: Callable[[str], None], recursive: bool = False, debounce_time: float = 2.0) -> None:
        self.watch_directory = watch_directory
        self.on_file_created = on_file_created
        self.recursive = recursive
        self.debounce_time = debounce_time
        
        self.observer = None
        self.is_watching = False
    
    def start_watching(self) -> bool:
        """Start monitoring the target directory."""
        try:
            watch_path = Path(self.watch_directory)
            if not watch_path.exists() or not watch_path.is_dir():
                logger.error(f"Directory does not exist or is not a folder: {self.watch_directory}")
                return False
            
            event_handler = SmartSortEventHandler(self.on_file_created, self.debounce_time)
            
            self.observer = Observer()
            self.observer.schedule(event_handler, str(watch_path), recursive=self.recursive)
            self.observer.start()
            
            self.is_watching = True
            logger.info(f"Started watching directory: {self.watch_directory}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start watcher: {e}")
            self.is_watching = False
            return False
    
    def stop_watching(self) -> bool:
        """Stop monitoring the directory."""
        try:
            if self.observer:
                self.observer.stop()
                self.observer.join(timeout=5)
                self.observer = None
            
            self.is_watching = False
            logger.info("Stopped watching directory.")
            return True
        except Exception as e:
            logger.error(f"Failed to stop watcher: {e}")
            return False
        
    def is_active(self) -> bool:
        """Check if the watcher is currently active."""
        return self.is_watching