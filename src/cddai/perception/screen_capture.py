from __future__ import annotations

import logging
import re
import time
from typing import Any

import pexpect

from ..execution.terminal_controller import TerminalController

logger = logging.getLogger(__name__)

_STABILITY_THRESHOLD_SECONDS = 0.1  # 100ms without changes
_CHECK_INTERVAL_SECONDS = 0.01  # 10ms polling cadence
_ANSI_PATTERN = re.compile(r"\033\[[0-9;]*m")


class ScreenCapture:
    """Capture ASCII screen output from the CDDA terminal."""

    def __init__(self, terminal_controller: TerminalController) -> None:
        self.terminal = terminal_controller
        self._last_capture: str = ""

    def capture_screen(self) -> str:
        """Capture the current terminal screen buffer."""
        process = getattr(self.terminal, "process", None)
        if process is None:
            logger.warning("Screen capture requested without an active terminal process")
            return self._last_capture

        stabilized = self._wait_for_stable_output()

        buffer = getattr(process, "before", "") or ""
        output = str(buffer)

        if not output and self._last_capture:
            output = self._last_capture
        else:
            self._last_capture = output

        if stabilized:
            logger.debug("Captured %s characters from terminal output", len(output))
        else:
            logger.warning(
                "Screen capture timeout; returning possibly incomplete output (%s chars)",
                len(output),
            )

        return output

    def _wait_for_stable_output(self, timeout_ms: int = 500) -> bool:
        """Wait for terminal output to stabilize, returning False on timeout."""
        process = getattr(self.terminal, "process", None)
        if process is None:
            return False

        timeout_seconds = max(timeout_ms, 0) / 1000.0
        start_time = time.perf_counter()
        last_change_time = start_time
        last_snapshot = self._snapshot_output(process)

        while time.perf_counter() - start_time < timeout_seconds:
            self._pump_process(process)
            current_snapshot = self._snapshot_output(process)
            if current_snapshot != last_snapshot:
                last_snapshot = current_snapshot
                last_change_time = time.perf_counter()
                continue

            if time.perf_counter() - last_change_time >= _STABILITY_THRESHOLD_SECONDS:
                return True

        return False

    @staticmethod
    def _snapshot_output(process: Any) -> str:
        """Return a snapshot of current process output."""
        snapshot = getattr(process, "before", "") or ""
        return str(snapshot)

    def strip_ansi_codes(self, text: str) -> str:
        """Remove ANSI escape sequences from text."""
        if not text:
            return ""
        return _ANSI_PATTERN.sub("", text)

    @staticmethod
    def _pump_process(process: Any) -> None:
        """Drive the underlying pexpect process so buffers refresh."""
        expect = getattr(process, "expect", None)
        if callable(expect):
            try:
                expect([pexpect.TIMEOUT], timeout=_CHECK_INTERVAL_SECONDS)
            except pexpect.TIMEOUT:
                # TIMEOUT simply signals no new data within window.
                pass
            except Exception as exc:  # noqa: BLE001 - best-effort poll
                logger.debug("Screen capture polling failed: %s", exc)
                time.sleep(_CHECK_INTERVAL_SECONDS)
        else:
            time.sleep(_CHECK_INTERVAL_SECONDS)
