from __future__ import annotations

import logging
import re
import time
from typing import Any, Optional

import pexpect

from ..execution.terminal_controller import (
    TERMINAL_COLUMNS,
    TERMINAL_ROWS,
    TerminalController,
)

logger = logging.getLogger(__name__)

_STABILITY_THRESHOLD_SECONDS = 0.1  # 100ms without changes
_CHECK_INTERVAL_SECONDS = 0.1  # 100ms polling cadence (CDDA output rate requires longer intervals)
_ANSI_PATTERN = re.compile(r"\033\[[0-9;]*m")


class ScreenCapture:
    """Capture ASCII screen output from the CDDA terminal."""

    def __init__(self, terminal_controller: TerminalController) -> None:
        self.terminal = terminal_controller
        self._last_capture: str = ""
        self._raw_last_capture: str = ""
        self._frame_rows = TERMINAL_ROWS
        self._frame_cols = TERMINAL_COLUMNS
        # Keep only enough history to reconstruct a single frame with some slack.
        self._screen_buffer_size: int = 200_000
        self._capture_buffer: str = ""
        self._pexpect_logger: Optional[_BufferLogger] = None

    def start_logging(self) -> None:
        """Ensure logging is attached to the current terminal process (if any)."""
        process = getattr(self.terminal, "process", None)
        if process is not None:
            self._ensure_logging(process)

    def capture_screen(self) -> str:
        """Capture the current terminal screen buffer."""
        process = getattr(self.terminal, "process", None)
        if process is None:
            logger.warning("Screen capture requested without an active terminal process")
            return self._last_capture

        self._ensure_logging(process)

        stabilized = self._wait_for_stable_output()

        # Do a final pump with longer timeout to ensure all data is processed into 'before'
        # Use 0.5s timeout - enough for CDDA to output data without excessive delays
        try:
            process.expect([pexpect.TIMEOUT], timeout=0.5)
        except pexpect.TIMEOUT:
            pass
        except Exception as exc:  # noqa: BLE001
            logger.debug("Final pump failed: %s", exc)

        # Always use process.before as primary source (it's most reliable after expect())
        snapshot = getattr(process, "before", "")
        if snapshot:
            self._capture_buffer = str(snapshot)
        else:
            # Fallback: try read_nonblocking if before is empty
            try:
                chunk = process.read_nonblocking(self._screen_buffer_size, timeout=0)
                if chunk:
                    self._capture_buffer = chunk
            except (pexpect.TIMEOUT, OSError):
                pass
            except Exception as exc:  # noqa: BLE001
                logger.debug("read_nonblocking failed: %s", exc)

        if len(self._capture_buffer) > self._screen_buffer_size:
            self._capture_buffer = self._capture_buffer[-self._screen_buffer_size :]

        full_output = self._capture_buffer

        frame = self._extract_frame(full_output)

        if frame:
            self._last_capture = frame
            self._raw_last_capture = full_output
        elif self._last_capture:
            frame = self._last_capture
            full_output = self._raw_last_capture

        if stabilized:
            logger.debug("Captured frame with %s characters", len(frame))
        else:
            logger.warning(
                "Screen capture timeout; returning possibly incomplete frame (%s chars)",
                len(frame),
            )

        return frame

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

    def _extract_frame(self, text: str) -> str:
        """Extract the most recent terminal frame (rows × cols)."""
        if not text:
            return ""

        # Split on newline boundaries, keeping the most recent terminal-height lines.
        lines = re.split(r"\r?\n", text)
        if len(lines) >= self._frame_rows:
            lines = lines[-self._frame_rows :]

        grid = [list(" " * self._frame_cols) for _ in range(self._frame_rows)]
        row = 0
        col = 0
        i = 0

        def clamp_position(r: int, c: int) -> tuple[int, int]:
            return max(0, min(self._frame_rows - 1, r)), max(0, min(self._frame_cols - 1, c))

        def scroll_if_needed(current_row: int) -> int:
            if current_row < self._frame_rows:
                return current_row
            # Scroll up by one line
            grid.pop(0)
            grid.append(list(" " * self._frame_cols))
            return self._frame_rows - 1

        while i < len(text):
            ch = text[i]

            if ch == "\x1b":
                if i + 1 < len(text) and text[i + 1] == "[":
                    j = i + 2
                    params = ""
                    while j < len(text) and text[j] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz@":
                        params += text[j]
                        j += 1
                    if j >= len(text):
                        break
                    command = text[j]
                    parts = [p for p in params.split(";") if p]

                    if command in {"H", "f"}:  # Cursor position
                        r = int(parts[0]) if parts else 1
                        c = int(parts[1]) if len(parts) > 1 else 1
                        row, col = clamp_position(r - 1, c - 1)
                    elif command == "J":  # Clear screen
                        if not parts or parts[0] in {"0", "2"}:
                            grid = [list(" " * self._frame_cols) for _ in range(self._frame_rows)]
                            row = col = 0
                        elif parts[0] == "1":
                            for rr in range(0, row + 1):
                                for cc in range(self._frame_cols):
                                    grid[rr][cc] = " "
                    elif command == "K":  # Clear line
                        mode = parts[0] if parts else "0"
                        if mode == "0":  # clear to end of line
                            for cc in range(col, self._frame_cols):
                                grid[row][cc] = " "
                        elif mode == "1":  # clear to start
                            for cc in range(0, col + 1):
                                grid[row][cc] = " "
                        elif mode == "2":  # whole line
                            for cc in range(self._frame_cols):
                                grid[row][cc] = " "
                    elif command == "m":  # style; ignore
                        pass
                    elif command == "G":  # Cursor horizontal absolute
                        if parts:
                            col = max(0, min(self._frame_cols - 1, int(parts[0]) - 1))
                    elif command == "A":  # Cursor up
                        amount = int(parts[0]) if parts else 1
                        row = max(0, row - amount)
                    elif command == "B":  # Cursor down
                        amount = int(parts[0]) if parts else 1
                        row += amount
                        row = scroll_if_needed(row)
                    elif command == "C":  # Cursor forward
                        amount = int(parts[0]) if parts else 1
                        col = min(self._frame_cols - 1, col + amount)
                    elif command == "D":  # Cursor backward
                        amount = int(parts[0]) if parts else 1
                        col = max(0, col - amount)

                    i = j + 1
                    continue
                elif i + 1 < len(text) and text[i + 1] == "(":
                    # Character set selection: ESC ( X (e.g., ESC(0 = line drawing, ESC(B = ASCII)
                    # Skip the sequence (ESC, '(', and the character set indicator)
                    if i + 2 < len(text):
                        i += 3
                    else:
                        i += 2  # Incomplete sequence at end
                    continue
                # Unsupported escape; skip
                i += 1
                continue

            if ch == "\r":
                col = 0
            elif ch == "\n":
                col = 0
                row += 1
                row = scroll_if_needed(row)
            else:
                if 0 <= row < self._frame_rows and 0 <= col < self._frame_cols:
                    grid[row][col] = ch
                    col += 1
                    if col >= self._frame_cols:
                        col = 0
                        row += 1
                        row = scroll_if_needed(row)
            i += 1

        return "\n".join("".join(line) for line in grid)

    def _ensure_logging(self, process: pexpect.spawn) -> None:
        """Attach a logfile_read hook so we capture every byte pexpect sees."""
        if self._pexpect_logger is None or process.logfile_read is not self._pexpect_logger:
            self._pexpect_logger = _BufferLogger(self)
            process.logfile_read = self._pexpect_logger


class _BufferLogger:
    """File-like object that appends pexpect output to the capture buffer."""

    def __init__(self, capture: ScreenCapture) -> None:
        self._capture = capture

    def write(self, data: str) -> None:  # pragma: no cover - pexpect integration
        if not data:
            return
        if isinstance(data, bytes):
            try:
                data = data.decode("utf-8", errors="ignore")
            except Exception:  # pragma: no cover - best effort decode
                data = data.decode(errors="ignore")
        buffer = self._capture._capture_buffer + data
        if len(buffer) > self._capture._screen_buffer_size:
            buffer = buffer[-self._capture._screen_buffer_size :]
        self._capture._capture_buffer = buffer

    def flush(self) -> None:  # pragma: no cover - no-op for compatibility
        pass
