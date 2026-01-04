#!/usr/bin/env python3
"""Test if CDDA stays alive when we send keypresses."""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cddai.config import get_cdda_executable_path
from cddai.execution.terminal_controller import TerminalController
from cddai.perception.screen_capture import ScreenCapture

def main():
    print("Testing CDDA with keypress interaction...")

    cdda_path = get_cdda_executable_path()
    terminal = TerminalController(cdda_path)
    screen_capture = ScreenCapture(terminal)

    try:
        terminal.spawn_game()
        print("✓ CDDA spawned")
        time.sleep(3)

        # Capture initial screen
        screen = screen_capture.capture_screen()
        print(f"✓ Screen captured ({len(screen)} chars)")
        print(f"Screen sample: {screen[:200]}")

        # Try sending a keypress
        print("\n⚡ Sending keypress 'N' (new game)...")
        success = terminal.send_keypress("N")
        print(f"Keypress result: {success}")

        # Check if still alive
        time.sleep(2)
        if terminal.is_alive():
            print("✓ CDDA still alive after keypress!")

            # Try another
            print("\n⚡ Sending Enter...")
            terminal.send_keypress("\n")
            time.sleep(2)

            if terminal.is_alive():
                print("✓ CDDA still alive after 2nd keypress!")
            else:
                print("✗ CDDA died after 2nd keypress")
                print(f"Exit status: {terminal.get_exit_status()}")
        else:
            print("✗ CDDA died after 1st keypress")
            print(f"Exit status: {terminal.get_exit_status()}")

        terminal.close()
        return 0

    except Exception as exc:
        print(f"✗ FAILED: {exc}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
