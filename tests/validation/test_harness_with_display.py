#!/usr/bin/env python3
"""
Test harness with LIVE DISPLAY - Watch the AI play CDDA in real-time!

This version redirects CDDA's terminal output to your screen so you can watch
the AI make decisions and see the game being played.

Usage:
    # Watch a single test run:
    python tests/validation/test_harness_with_display.py --attempts 1 --batch-name "watch-demo"

    # Watch with API mode (autonomous):
    ANTHROPIC_API_KEY=sk-ant-... python tests/validation/test_harness_with_display.py --attempts 1
"""

import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Monkey-patch TerminalController to enable display mode
import pexpect
from cddai.execution import terminal_controller

DISPLAY_STREAM = None
DEVNULL = None
DISPLAY_ROWS = int(os.environ.get("CDDA_DISPLAY_ROWS", "70"))
DISPLAY_COLS = int(os.environ.get("CDDA_DISPLAY_COLS", "220"))
original_spawn = terminal_controller.TerminalController.spawn_game

def spawn_game_with_display(self) -> None:
    """Launch CDDA with output echoed to terminal."""
    import logging
    logger = logging.getLogger(__name__)
    logger.info("Spawning CDDA process with LIVE DISPLAY: %s", self.cdda_path)

    try:
        cdda_dir = Path(self.cdda_path).parent
        process = pexpect.spawn(
            "/bin/sh",
            ["-c", f'cd "{str(cdda_dir)}" && export TERM=xterm-256color && "{str(self.cdda_path)}"'],
            encoding="utf-8",
            timeout=30,
        )
        process.setwinsize(DISPLAY_ROWS, DISPLAY_COLS)

        # 🎥 THIS IS THE KEY: Echo all output to the live display stream
        process.logfile_read = DISPLAY_STREAM or sys.stdout

        self.process = process
        import time
        self.last_activity_time = time.time()
        logger.info("CDDA process spawned successfully - OUTPUT IS LIVE!")

    except Exception as exc:
        logger.error("Failed to spawn CDDA: %s", exc)
        raise RuntimeError(f"Failed to spawn CDDA: {exc}") from exc

# Apply the patch
terminal_controller.TerminalController.spawn_game = spawn_game_with_display

# Now import and run the normal test harness
from tests.validation.test_harness_3day_survival import main

if __name__ == "__main__":
    DISPLAY_STREAM = sys.stdout

    print("\n" + "="*80)
    print("🎥 LIVE DISPLAY MODE - You can now watch the AI play!")
    print("="*80)
    print("The game window will appear below. Watch as the AI:")
    print("  - Navigates menus")
    print("  - Explores the shelter")
    print("  - Responds to threats")
    print("  - Makes strategic decisions")
    print("="*80 + "\n")

    if "--log-file" not in sys.argv:
        default_log = PROJECT_ROOT / "logs" / "live_display.log"
        sys.argv.extend(["--log-file", str(default_log)])
    if "--no-console-log" not in sys.argv:
        sys.argv.append("--no-console-log")

    DEVNULL = open(os.devnull, "w", encoding="utf-8")
    sys.stdout = DEVNULL
    sys.stderr = DEVNULL

    try:
        exit_code = main()
    finally:
        sys.stdout = DISPLAY_STREAM
        sys.stderr = DISPLAY_STREAM
        if DEVNULL:
            DEVNULL.close()

    sys.exit(exit_code)
