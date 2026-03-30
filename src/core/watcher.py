"""
File Watcher - Real-time directory monitoring using watchdog.
"""

from __future__ import annotations

import logging
import threading
from pathlib import Path
from typing import Optional, Callable
from watchdog.observers import Observer, ObserverType
from watchdog.events import FileSystemEventHandler, FileModifiedEvent

logger = logging.getLogger(__name__)

class SmartSortEventHandler(FileSystemEventHandler):
    """Custom event handler for SmartSort file monitoring."""
    
    def __init__(
        self,
        on_file_created: Callable[[str], None],
        on_file_deleted: Optional[Callable[[str], None]] = None,
        debounce_time: float = 2.0,
    ) -> None:
        super().__init__()
        self.on_file_created = on_file_created
        self.on_file_deleted = on_file_deleted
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
    
    def on_deleted(self, event: FileModifiedEvent) -> None:
        """Handle file deletion events."""
        if event.is_directory:
            return

        file_path = event.src_path
        logger.debug(f"File deleted: {file_path}")

        if file_path in self.event_timers:
            timer = self.event_timers[file_path]
            if timer.is_alive():
                timer.cancel()
            self.event_timers.pop(file_path, None)

        if self.on_file_deleted:
            try:
                self.on_file_deleted(file_path)
            except Exception as exc:
                logger.error(f"Delete callback failed for {file_path}: {exc}")

    def _schedule_processing(self, event: FileModifiedEvent) -> None:
        """Schedule processing of the file event with debounce."""
        file_path = event.src_path
        
        if file_path in self.event_timers:
            timer = self.event_timers[file_path]
            if timer.is_alive():
                timer.cancel()
        
        timer = threading.Timer(
            self.debounce_time,
            self.on_file_created,
            args=(file_path,)
        )
        self.event_timers[file_path] = timer
        timer.start()

    def stop(self) -> None:
        """Cancel all active debounce timers."""
        for timer in self.event_timers.values():
            if timer.is_alive():
                timer.cancel()
        self.event_timers.clear()
        

class DirectoryWatcher:
    """Watches one directory for file changes."""
    
    def __init__(
        self,
        watch_directory: str,
        on_file_created: Callable[[str], None],
        on_file_deleted: Optional[Callable[[str], None]] = None,
        recursive: bool = False,
        debounce_time: float = 2.0,
    ) -> None:
        self.watch_directory = watch_directory
        self.on_file_created = on_file_created
        self.on_file_deleted = on_file_deleted
        self.recursive = recursive
        self.debounce_time = debounce_time
        
        self.observer = None
        self.event_handler: Optional[SmartSortEventHandler] = None
        self.is_watching = False
    
    def start_watching(self) -> bool:
        """Start monitoring the target directory."""
        try:
            watch_path = Path(self.watch_directory)
            if not watch_path.exists() or not watch_path.is_dir():
                logger.error(f"Directory does not exist or is not a folder: {self.watch_directory}")
                return False
            
            self.event_handler = SmartSortEventHandler(
                self.on_file_created,
                self.on_file_deleted,
                self.debounce_time,
            )
            
            self.observer = Observer()
            self.observer.schedule(self.event_handler, str(watch_path), recursive=self.recursive)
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
            if self.event_handler:
                self.event_handler.stop()

            if self.observer:
                self.observer.stop()
                self.observer.join(timeout=1)
                if self.observer.is_alive():
                    logger.warning("Watcher observer did not stop within 1 second.")
                self.observer = None
            self.event_handler = None
            
            self.is_watching = False
            logger.info("Stopped watching directory.")
            return True
        except Exception as e:
            logger.error(f"Failed to stop watcher: {e}")
            return False
        
    def is_active(self) -> bool:
        """Check if the watcher is currently active."""
        return self.is_watching