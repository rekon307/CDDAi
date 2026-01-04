#!/usr/bin/env python3
"""Capture CDDA error message."""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cddai.config import get_cdda_executable_path
from cddai.execution.terminal_controller import TerminalController
from cddai.perception.screen_capture import ScreenCapture

def main():
    cdda_path = get_cdda_executable_path()
    terminal = TerminalController(cdda_path)
    screen_capture = ScreenCapture(terminal)

    try:
        terminal.spawn_game()
        time.sleep(3)

        # Capture full screen
        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        print("="*80)
        print("FULL CDDA SCREEN OUTPUT:")
        print("="*80)
        print(clean)
        print("="*80)

        terminal.close()
        return 0

    except Exception as exc:
        print(f"Error: {exc}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
