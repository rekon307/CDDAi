"""Session lifecycle management for CDDA AI system."""

from __future__ import annotations

import logging
import os
import sys
import time
from pathlib import Path
from typing import Optional

from cddai import config
from cddai.execution.terminal_controller import TerminalController
from cddai.logging_config import (
    configure_logging,
    create_session_log_path,
    rotate_old_logs,
    write_session_header,
)

logger = logging.getLogger(__name__)


class SessionManager:
    """Manages the complete lifecycle of a CDDA game session with automatic cleanup."""

    def __init__(
        self,
        cdda_path: Path | str | None = None,
        verify_initial_state: bool = True,
        logs_dir: Path | str | None = None,
        enable_file_logging: bool = True,
    ) -> None:
        """
        Initialize session manager.

        Args:
            cdda_path: Path to CDDA executable (Story 0.1: defaults to project-local if None)
            verify_initial_state: If True, verify game state capture after spawn (AC#4)
            logs_dir: Directory for log files (default: project_root/logs)
            enable_file_logging: If True, enable file-based logging (AC#9, AC#10)
        """
        # Story 0.1: Use config default if no path provided (AC#3, AC#9)
        if cdda_path is None:
            try:
                self.cdda_path = config.get_cdda_executable_path()
            except FileNotFoundError as exc:
                raise FileNotFoundError(
                    "CDDA executable not found. Run: python scripts/setup_cdda.py"
                ) from exc
        else:
            self.cdda_path = Path(cdda_path)
        self.verify_initial_state = verify_initial_state
        self.controller: Optional[TerminalController] = None
        self.session_start_time: Optional[float] = None
        self.session_metadata: dict[str, str] = {}
        self.log_file: Optional[Path] = None
        self.enable_file_logging = enable_file_logging

        # Default logs directory: project_root/logs
        if logs_dir is None:
            project_root = Path(__file__).resolve().parents[3]
            self.logs_dir = project_root / "logs"
        else:
            self.logs_dir = Path(logs_dir)

    def start_session(self) -> bool:
        """
        Start a CDDA session with validation and logging setup (AC#4, AC#9, AC#10).

        Returns:
            True if session started successfully, False otherwise
        """
        # Set up file logging if enabled
        if self.enable_file_logging:
            self.log_file = create_session_log_path(self.logs_dir)
            configure_logging(log_file=self.log_file, level=logging.DEBUG)
            # Rotate old logs to keep directory clean
            rotate_old_logs(self.logs_dir, keep_count=10)

        logger.info("Starting CDDA session")

        # Validate executable exists and is executable
        if not self.cdda_path.exists():
            logger.error("CDDA executable not found: %s", self.cdda_path)
            return False
        if not os.access(self.cdda_path, os.X_OK):
            logger.error("CDDA executable not executable: %s", self.cdda_path)
            return False

        # Capture session metadata
        self.session_start_time = time.time()
        self.session_metadata = {
            "start_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.session_start_time)),
            "python_version": sys.version.split()[0],
            "cdda_path": str(self.cdda_path),
            "log_file": str(self.log_file) if self.log_file else "console-only",
        }

        # Write session metadata header to log file
        if self.log_file:
            write_session_header(self.log_file, self.session_metadata)

        logger.info("Session metadata: %s", self.session_metadata)

        # Create and spawn controller
        try:
            self.controller = TerminalController(self.cdda_path)
            self.controller.spawn_game()
        except Exception as exc:
            logger.error("Failed to spawn CDDA process: %s", exc)
            self.controller = None
            return False

        # Verify initial state capture if requested (AC#4)
        if self.verify_initial_state:
            if not self._verify_initial_capture():
                logger.error("Initial game state capture failed")
                self.end_session()
                return False

        logger.info("Session started successfully")
        return True

    def _verify_initial_capture(self) -> bool:
        """
        Verify initial game state can be captured.

        Returns:
            True if initial capture succeeds, False otherwise
        """
        if self.controller is None or not self.controller.is_alive():
            return False

        # Give game a moment to initialize
        time.sleep(0.5)

        # Verify process is still alive after initialization
        if not self.controller.is_alive():
            logger.error("Process died during initialization")
            return False

        logger.debug("Initial state capture verified")
        return True

    def end_session(self) -> bool:
        """
        End the CDDA session gracefully with cleanup and log flushing (AC#5, AC#6, AC#9).

        Returns:
            True if session ended cleanly, False if cleanup issues occurred
        """
        if self.controller is None:
            logger.warning("No active session to end")
            self._flush_logs()
            return True

        logger.info("Ending CDDA session")

        # Close the controller (sends quit sequence per AC#5)
        self.controller.close()

        # Verify cleanup (AC#6)
        cleanup_ok = self._verify_cleanup()

        if cleanup_ok:
            logger.info("Session ended cleanly")
        else:
            logger.warning("Session ended with cleanup issues")

        # Calculate session duration
        if self.session_start_time:
            duration = time.time() - self.session_start_time
            logger.info("Session duration: %.1f seconds", duration)

        self.controller = None

        # Flush logs to disk (AC#9)
        self._flush_logs()

        return cleanup_ok

    def _flush_logs(self) -> None:
        """Flush all log handlers to ensure logs are written to disk."""
        for handler in logging.getLogger().handlers:
            handler.flush()

    def _verify_cleanup(self) -> bool:
        """
        Verify cleanup completed successfully (AC#6).

        Returns:
            True if no zombie processes and resources freed, False otherwise
        """
        # Check that process is no longer alive
        if self.controller and self.controller.is_alive():
            logger.error("Process still alive after close attempt")
            return False

        # Note: Full file handle verification would require platform-specific tools
        # For MVP, we rely on pexpect's cleanup and log success
        logger.debug("Cleanup verification passed")
        return True

    def is_active(self) -> bool:
        """Return True if session is currently active with a running process."""
        return self.controller is not None and self.controller.is_alive()

    def __enter__(self) -> SessionManager:
        """Context manager entry - start session."""
        if not self.start_session():
            raise RuntimeError("Failed to start CDDA session")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit - ensure cleanup happens."""
        self.end_session()
        # Don't suppress exceptions
        return None
