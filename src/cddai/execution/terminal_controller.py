from __future__ import annotations

import logging
import os
import signal
import time
from pathlib import Path
from typing import Optional

import pexpect
import string

from cddai import config

logger = logging.getLogger(__name__)

TERMINAL_ROWS = 24
TERMINAL_COLUMNS = 80
DEFAULT_TIMEOUT_SECONDS = 30
HANG_TIMEOUT_SECONDS = 10

# Map knowledge base key names to terminal sequences (Story 2.3 Task 6)
# These mappings allow AIInterface to use descriptive key names from cdda_controls.json
# while TerminalController sends the correct terminal escape sequences
KEY_TRANSLATIONS = {
    "RETURN": "\n",
    "Esc": "\x1b",  # ESC
    "Tab": "\t",
    "BACKTAB": "\x1b[Z",  # Shift+Tab
    "Up Arrow": "\x1b[A",
    "Down Arrow": "\x1b[B",
    "Right Arrow": "\x1b[C",
    "Left Arrow": "\x1b[D",
    "Home": "\x1b[H",
    "End": "\x1b[F",
    "Page Up": "\x1b[5~",
    "Page Down": "\x1b[6~",
    "F1": "\x1bOP",
    "F5": "\x1b[15~",
}

# Valid keys: single alphanumeric/space/newline/common punctuation PLUS all translated terminal sequences
# Story 2.6: Added CDDA menu characters: ! @ + - * / . , ; : ? ( ) [ ] { } < > = _ ~
VALID_KEYS = set(string.printable) | set(KEY_TRANSLATIONS.values())


class TerminalController:
    """Controls a CDDA process lifecycle via pexpect."""

    def __init__(self, cdda_path: Path | str | None = None) -> None:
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

        if not self.cdda_path.exists():
            raise FileNotFoundError(f"CDDA executable not found: {self.cdda_path}")
        if not os.access(self.cdda_path, os.X_OK):
            raise PermissionError(f"CDDA executable not executable: {self.cdda_path}")

        self.process: Optional[pexpect.spawn] = None
        self.last_activity_time: float = time.time()

    def spawn_game(self) -> None:
        """Launch the CDDA process with the configured executable."""
        logger.info("Spawning CDDA process: %s", self.cdda_path)
        try:
            # Story 0.1: Use /bin/sh wrapper to handle paths with spaces in pexpect
            # pexpect has issues with spaces in executable paths, so we use shell wrapper
            # CRITICAL: Wrap path in double quotes to handle spaces correctly
            # Story 2.6: Set TERM environment variable for ncurses to work properly
            # Story 2.6: Change to CDDA directory so it can find ./data/ folder
            cdda_dir = Path(self.cdda_path).parent
            process = pexpect.spawn(
                "/bin/sh",
                ["-c", f'cd "{str(cdda_dir)}" && export TERM=xterm-256color && "{str(self.cdda_path)}"'],
                encoding="utf-8",
                timeout=DEFAULT_TIMEOUT_SECONDS,
            )
            process.setwinsize(TERMINAL_ROWS, TERMINAL_COLUMNS)
            self.process = process
            self.last_activity_time = time.time()
            logger.info("CDDA process spawned successfully")
        except Exception as exc:  # noqa: BLE001 - propagate as RuntimeError per spec
            logger.error("Failed to spawn CDDA: %s", exc)
            self.process = None
            raise RuntimeError(f"Failed to spawn CDDA: {exc}") from exc

    def send_keypress(self, key: str) -> bool:
        """
        Validate and send a single keypress to the CDDA process.

        Args:
            key: Either a single character or a knowledge-base key name (e.g., 'RETURN', 'Esc', 'Up Arrow')

        Returns:
            True if keypress was sent successfully, False if rejected (invalid key or dead process)
        """
        # Translate knowledge base key names to terminal sequences (Story 2.3 Task 6)
        translated_key = KEY_TRANSLATIONS.get(key, key)

        # Validate the translated key (not the original)
        if translated_key not in VALID_KEYS:
            logger.warning("Invalid keypress rejected: %r (translated from %r, not in whitelist)", translated_key, key)
            return False

        if not self.is_alive() or self.process is None:
            logger.warning("Cannot send keypress: CDDA process is not alive")
            return False

        logger.debug("Sending keypress: %r (original: %r)", translated_key, key if key != translated_key else "same")
        self.process.send(translated_key)
        self.last_activity_time = time.time()
        time.sleep(0.1)
        return True

    def is_alive(self) -> bool:
        """Return True if the underlying process is running."""
        return self.process is not None and self.process.isalive()

    def get_exit_status(self) -> Optional[int]:
        """Return the exit status of the process if it has terminated."""
        if self.process is None:
            return None
        if self.process.isalive():
            return None
        return self.process.exitstatus

    def check_health(self) -> tuple[bool, str]:
        """
        Check process health for crashes and hangs.

        Returns:
            (is_healthy, message) tuple where:
            - is_healthy: True if process is running normally
            - message: Diagnostic message describing the issue (empty if healthy)
        """
        # Check for process crash
        if not self.is_alive():
            exit_code = self.get_exit_status()
            if exit_code is not None:
                error_msg = f"CDDA process crashed with exit code {exit_code}"
                logger.error(
                    "%s at %s",
                    error_msg,
                    time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
                )
                return False, error_msg
            else:
                error_msg = "CDDA process is not running (no exit code available)"
                logger.error("%s", error_msg)
                return False, error_msg

        # Check for terminal hang (timeout)
        elapsed = time.time() - self.last_activity_time
        if elapsed > HANG_TIMEOUT_SECONDS:
            warning_msg = (
                f"Terminal hang detected: no activity for {elapsed:.1f}s "
                f"(threshold: {HANG_TIMEOUT_SECONDS}s)"
            )
            logger.warning(
                "%s - Last activity at %s",
                warning_msg,
                time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.last_activity_time)),
            )
            return False, warning_msg

        return True, ""

    def close(self) -> None:
        """Attempt graceful shutdown with force-kill fallback."""
        if self.process is None or not self.process.isalive():
            self.process = None
            return

        logger.info("Closing CDDA process")
        try:
            self.process.send("Q")
            time.sleep(0.5)
            self.process.send("y")
            self.process.expect(pexpect.EOF, timeout=5)
            logger.info("CDDA closed cleanly")
        except pexpect.TIMEOUT:
            logger.warning("CDDA did not close cleanly; sending SIGTERM")
            try:
                self.process.kill(signal.SIGTERM)
            except Exception as exc:  # noqa: BLE001 - best effort to terminate
                logger.error("Failed to terminate CDDA process: %s", exc)
        finally:
            self.process = None

    def restart(self) -> None:
        """Restart the CDDA process, closing any running instance first."""
        logger.warning("Restarting CDDA process")
        self.close()
        self.spawn_game()
