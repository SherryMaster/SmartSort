"""
Scheduler - Periodic task scheduling for automatic sorting.
"""

import logging
import threading
from typing import Callable, Optional

logger = logging.getLogger(__name__)

class TaskScheduler:
    def __init__(self, interval_seconds: int = 300):
        self.interval_seconds = interval_seconds
        self.task = None
        self.is_running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
    
    def start(self, task_func: Callable, task_name: str = "Task") -> bool:
        try:
            if self.is_running:
                logger.warning(f"Scheduler already running.")
                return False
            
            self._stop_event.clear()
            self.is_running = True
            self._thread = threading.Thread(
                target=self._run_scheduler,
                args=(task_func, task_name),
                daemon=True
            )
            self._thread.start()
            logger.info(f"Scheduler started: {task_name} every {self.interval_seconds} seconds.")
            return True
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
            self.is_running = False
            return False
    
    def stop(self) -> bool:
        try:
            self.is_running = False
            self._stop_event.set()
            if self._thread:
                self._thread.join(timeout=1)
                if self._thread.is_alive():
                    logger.warning("Scheduler thread did not stop within 1 second.")
                else:
                    self._thread = None
            logger.info("Scheduler stopped.")
            return True
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")
            return False

    def update_interval(self, new_interval: int) -> bool:
        if new_interval <= 0:
            logger.error("Interval must be a positive integer.")
            return False
        
        self.interval_seconds = new_interval
        logger.info(f"Interval updated to {self.interval_seconds} seconds.")
        return True
    
    def _run_scheduler(self, task_func: Callable, task_name: str):
        while not self._stop_event.is_set():
            try:
                logger.debug(f"Executing scheduled task: {task_name}")
                task_func()
            except Exception as e:
                logger.error(f"Error executing task '{task_name}': {e}")

            if self._stop_event.wait(self.interval_seconds):
                break

        self.is_running = False