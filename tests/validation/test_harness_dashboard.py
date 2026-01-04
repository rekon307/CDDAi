#!/usr/bin/env python3
"""
Interactive dashboard for observing Story 2.6 test runs.

This runner keeps the autonomous harness intact while presenting a cleaned-up
view of the current CDDA screen, vitals, nearby entities, and harness logs in a
single terminal window. It avoids the visual corruption that occurs when raw
ncurses output and Python logging share stdout.
"""

from __future__ import annotations

import argparse
import builtins
import logging
import re
import sys
import threading
import time
from collections import deque
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import pexpect

# Ensure project modules are importable when executing via `python -m`
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tests.validation.test_harness_3day_survival import TestHarness  # noqa: E402
from cddai.execution import terminal_controller  # noqa: E402
from cddai.perception.screen_capture import ScreenCapture  # noqa: E402
from cddai.perception.screen_parser import ScreenParser  # noqa: E402

ANSI_ESCAPE_RE = re.compile(
    r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~]|\([0-9A-Za-z]{1,3}|\)[0-9A-Za-z]{1,3})"
)
CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0B-\x1F\x7F]")
RE_TURN = re.compile(r"\bTurn\s+(?P<num>\d+)")


class Dashboard:
    """Render CDDA state snapshots and harness logs without corrupting stdout."""

    def __init__(
        self,
        *,
        max_map_lines: int = 40,
        max_map_width: int = 180,
        max_log_lines: int = 25,
        min_render_interval: float = 0.1,
    ) -> None:
        self.max_map_lines = max_map_lines
        self.max_map_width = max_map_width
        self._log_lines: deque[str] = deque(maxlen=max_log_lines)
        self._map_lines: List[str] = []
        self._state: Dict[str, str] = {
            "location": "Unknown",
            "health": "Unknown",
            "thirst": "Unknown",
            "hunger": "Unknown",
            "fatigue": "Unknown",
            "morale": "Unknown",
        }
        self._items: List[str] = []
        self._threats: List[str] = []
        self._turn_label: str = "?"
        self._lock = threading.Lock()
        self._last_render = 0.0
        self._min_render_interval = min_render_interval
        self._stop_event = threading.Event()

    def start(self) -> None:
        threading.Thread(target=self._refresh_loop, daemon=True).start()

    def stop(self) -> None:
        self._stop_event.set()
        self.render(force=True)
        sys.stdout.write("\033[?25h")  # show cursor
        sys.stdout.flush()

    def update_view(self, raw_text: str, parsed_state: Dict[str, object] | None) -> None:
        map_lines = self._build_map(raw_text)
        state_updates, items, threats = self._build_state(parsed_state)

        with self._lock:
            if map_lines:
                self._map_lines = map_lines
            for key, value in state_updates.items():
                self._state[key] = value
            self._items = items
            self._threats = threats
        self.render()

    def add_log(self, message: str) -> None:
        if not message:
            return
        lines = message.splitlines() or [message]
        with self._lock:
            for line in lines:
                stripped = line.rstrip()
                if not stripped:
                    continue
                self._log_lines.append(stripped)
                match = RE_TURN.search(stripped)
                if match:
                    self._turn_label = match.group("num")
        self.render()

    def render(self, *, force: bool = False) -> None:
        now = time.time()
        if not force and now - self._last_render < self._min_render_interval:
            return

        with self._lock:
            map_lines = list(self._map_lines)
            state_snapshot = dict(self._state)
            items = list(self._items)
            threats = list(self._threats)
            log_snapshot = list(self._log_lines)
            turn = self._turn_label

        self._last_render = now

        sys.stdout.write("\033[?25l")  # hide cursor
        sys.stdout.write("\033[2J\033[H")  # clear screen, home cursor
        sys.stdout.write("=== CDDA LIVE DASHBOARD ===\n")
        sys.stdout.write(f"Turn: {turn} | Location: {state_snapshot.get('location', 'Unknown')}\n")
        sys.stdout.write(
            "Health: {health}   Thirst: {thirst}   Hunger: {hunger}\n".format(**state_snapshot)
        )
        sys.stdout.write(
            "Fatigue: {fatigue}   Morale: {morale}\n".format(**state_snapshot)
        )

        sys.stdout.write("\n-- Nearby Items --\n")
        sys.stdout.write(self._format_list(items) + "\n")

        sys.stdout.write("\n-- Nearby Threats --\n")
        sys.stdout.write(self._format_list(threats) + "\n")

        sys.stdout.write("\n-- Map Snapshot --\n")
        if map_lines:
            for line in map_lines:
                sys.stdout.write(line + "\n")
        else:
            sys.stdout.write("(waiting for map data)\n")

        sys.stdout.write("\n-- Logs (latest first) --\n")
        for line in reversed(log_snapshot):
            sys.stdout.write(self._truncate(line, self.max_map_width) + "\n")
        sys.stdout.flush()

    def _refresh_loop(self) -> None:
        while not self._stop_event.is_set():
            self.render()
            time.sleep(0.5)

    def _build_map(self, raw_text: str) -> List[str]:
        if not raw_text:
            return []

        cleaned = self._clean_text(raw_text)
        lines: List[str] = []
        for line in cleaned.splitlines():
            composed = line.rstrip()
            if not composed:
                continue
            if "Filter" in composed and "Press ?" in composed:
                continue
            if composed.count("q") > self.max_map_width // 2:
                continue
            lines.append(self._truncate(composed, self.max_map_width))
            if len(lines) >= self.max_map_lines:
                break
        return lines

    def _build_state(
        self, parsed_state: Dict[str, object] | None
    ) -> Tuple[Dict[str, str], List[str], List[str]]:
        updates: Dict[str, str] = {}
        items: List[str] = []
        threats: List[str] = []

        if not isinstance(parsed_state, dict):
            return updates, items, threats

        def coerce(value: object, fallback: str = "Unknown") -> str:
            if value is None or value == "":
                return fallback
            return str(value)

        for key in ("health", "thirst", "hunger", "fatigue", "morale", "location"):
            value = parsed_state.get(key)
            if value not in (None, ""):
                updates[key] = coerce(value)

        raw_items = parsed_state.get("visible_items") or []
        if isinstance(raw_items, Iterable):
            items = [self._truncate(str(item), 60) for item in list(raw_items)[:8]]

        raw_threats = parsed_state.get("visible_threats") or []
        if isinstance(raw_threats, Iterable):
            threats = [self._truncate(str(threat), 40) for threat in list(raw_threats)[:8]]

        return updates, items, threats

    @staticmethod
    def _format_list(values: List[str]) -> str:
        if not values:
            return "None"
        return "\n".join(f"  • {value}" for value in values)

    @staticmethod
    def _truncate(text: str, limit: int) -> str:
        if len(text) <= limit:
            return text
        return text[: limit - 1] + "…"

    @staticmethod
    def _clean_text(raw_text: str) -> str:
        cleaned = raw_text.replace("\r", "")
        cleaned = ANSI_ESCAPE_RE.sub("", cleaned)
        cleaned = CONTROL_CHAR_RE.sub("", cleaned)
        cleaned = cleaned.encode("ascii", "ignore").decode("ascii", "ignore")
        return cleaned


class DashboardLogHandler(logging.Handler):
    """Route logging output to the dashboard while preserving logging semantics."""

    def __init__(self, dashboard: Dashboard) -> None:
        super().__init__()
        self.dashboard = dashboard

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
        except Exception:  # noqa: BLE001 - keep logging resilient
            return
        self.dashboard.add_log(msg)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Story 2.6 harness with live dashboard display")
    parser.add_argument("--attempts", type=int, default=1, help="Number of test attempts to run")
    parser.add_argument(
        "--batch-name",
        type=str,
        default=f"dashboard_{time.strftime('%Y%m%d_%H%M%S')}",
        help="Name recorded in summary reports",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "logs",
        help="Directory for decision logs and summary reports",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity for harness components",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run in simulation mode (no CDDA session, no API calls)",
    )
    parser.add_argument(
        "--screen-lines",
        type=int,
        default=40,
        help="Maximum number of map lines shown in the dashboard (increase for taller terminals)",
    )
    parser.add_argument(
        "--screen-width",
        type=int,
        default=180,
        help="Maximum width (characters) of rendered map lines (increase for wider terminals)",
    )
    return parser.parse_args()


def configure_logging(dashboard: Dashboard, level: str) -> None:
    handler = DashboardLogHandler(dashboard)
    handler.setLevel(getattr(logging, level))
    handler.setFormatter(logging.Formatter("%H:%M:%S | %(name)s | %(levelname)s | %(message)s"))
    logging.basicConfig(level=getattr(logging, level), handlers=[handler], force=True)


def install_print_hook(dashboard: Dashboard) -> callable:
    original_print = builtins.print
    buffer: List[str] = []

    def dashboard_print(*args: object, **kwargs: object) -> None:
        file_arg = kwargs.get("file", sys.stdout)
        if file_arg is not sys.stdout:
            original_print(*args, **kwargs)
            return

        sep = kwargs.get("sep", " ")
        end = kwargs.get("end", "\n")
        message = sep.join(str(arg) for arg in args)
        buffer.append(message)
        if end != "":
            combined = "".join(buffer)
            dashboard.add_log(combined)
            buffer.clear()

    builtins.print = dashboard_print
    return original_print


def install_spawn_hook(screen_lines: int, screen_width: int) -> callable:
    original_spawn = terminal_controller.TerminalController.spawn_game
    desired_rows = max(screen_lines, terminal_controller.TERMINAL_ROWS)
    desired_cols = max(screen_width, terminal_controller.TERMINAL_COLUMNS)

    def spawn_game_with_dimensions(self) -> None:  # type: ignore[override]
        original_spawn(self)
        process = getattr(self, "process", None)
        if process is None:
            return
        try:
            process.setwinsize(desired_rows, desired_cols)
        except pexpect.exceptions.ExceptionPexpect:
            pass

    terminal_controller.TerminalController.spawn_game = spawn_game_with_dimensions  # type: ignore[assignment]
    return original_spawn


def install_capture_hook(dashboard: Dashboard) -> callable:
    original_capture = ScreenCapture.capture_screen
    parser = ScreenParser()

    def capture_with_dashboard(self) -> str:  # type: ignore[override]
        raw = original_capture(self)
        parsed = None
        if raw:
            try:
                parsed = parser.parse_state(raw)
            except Exception:  # noqa: BLE001 - parsing is best-effort
                parsed = None
        dashboard.update_view(raw, parsed)
        return raw

    ScreenCapture.capture_screen = capture_with_dashboard  # type: ignore[assignment]
    return original_capture


def run() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    dashboard = Dashboard(
        max_map_lines=args.screen_lines,
        max_map_width=args.screen_width,
    )
    dashboard.start()

    configure_logging(dashboard, args.log_level)
    original_print = install_print_hook(dashboard)
    original_spawn = install_spawn_hook(args.screen_lines, args.screen_width)
    original_capture = install_capture_hook(dashboard)

    try:
        harness = TestHarness(args.output_dir, args.batch_name, dry_run=args.dry_run)
        dashboard.add_log("Starting Story 2.6 test harness (dashboard mode)")
        harness.run_test_batch(args.attempts)
        dashboard.add_log("Harness execution finished")
        return 0
    except KeyboardInterrupt:
        dashboard.add_log("Session interrupted by user")
        return 1
    except Exception as exc:  # noqa: BLE001 - ensure failure status is propagated
        logging.exception("Harness failed")
        dashboard.add_log(f"Unhandled exception: {exc}")
        return 1
    finally:
        dashboard.stop()
        builtins.print = original_print
        terminal_controller.TerminalController.spawn_game = original_spawn  # type: ignore[assignment]
        ScreenCapture.capture_screen = original_capture  # type: ignore[assignment]


if __name__ == "__main__":
    sys.exit(run())
