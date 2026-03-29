"""
Exception Handler - Centralized error handling and recovery.
"""

import logging
import sys
import threading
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


def _global_exception_hook(exc_type, exc_value, exc_traceback) -> None:
    """Log uncaught exceptions from the main thread."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    logger.critical(
        "Unhandled exception",
        exc_info=(exc_type, exc_value, exc_traceback),
    )


def _thread_exception_hook(args: threading.ExceptHookArgs) -> None:
    """Log uncaught exceptions from background threads."""
    if args.exc_value is None:
        logger.critical(
            f"Unhandled thread exception in '{args.thread.name if args.thread else 'unknown'}'"
        )
        return

    logger.critical(
        f"Unhandled thread exception in '{args.thread.name if args.thread else 'unknown'}'",
        exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
    )


def setup_global_exception_handlers() -> None:
    """Install process-wide exception handlers for main and worker threads."""
    sys.excepthook = _global_exception_hook
    threading.excepthook = _thread_exception_hook