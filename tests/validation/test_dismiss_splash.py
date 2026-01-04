#!/usr/bin/env python3
"""Test dismissing splash screen first."""

import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.perception.screen_capture import ScreenCapture

def main():
    cdda_path = project_root / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "cataclysm"
    session_manager = SessionManager(cdda_path, verify_initial_state=True)
    terminal = TerminalController(cdda_path)
    screen_capture = ScreenCapture(terminal)

    with session_manager:
        terminal.spawn_game()
        print("⏳ Waiting 3s for CDDA splash...")
        time.sleep(3)

        # Try to dismiss splash with multiple keys
        print("\n🔹 Attempting to dismiss splash screen...")
        for i in range(5):
            print(f"  Try {i+1}: Sending Space, Enter, Esc")
            terminal.send_keypress(" ")
            time.sleep(0.5)
            terminal.send_keypress("\n")
            time.sleep(0.5)
            terminal.send_keypress("Esc")
            time.sleep(1)

            # Check screen
            screen = screen_capture.capture_screen()
            clean = screen_capture.strip_ansi_codes(screen)

            if "new game" in clean.lower():
                print(f"  ✅ Main menu reached! (try {i+1})")
                break
        else:
            print("  ❌ Still no main menu")

        # Now try navigation
        print("\n🔹 Starting navigation...")
        time.sleep(2)

        sequence = [("n", "New Game"), ("\n", "World"), ("Down Arrow", "Down"), ("Down Arrow", "Down"), ("\n", "Select")]

        for key, desc in sequence:
            print(f"  {desc}: {repr(key)}")
            terminal.send_keypress(key)
            time.sleep(2)

        # Final check
        time.sleep(5)
        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        if any(w in clean.lower() for w in ["health:", "thirst:", "hunger:"]):
            print("\n✅ SUCCESS - Reached gameplay!")
        else:
            print("\n❌ FAILED - Still in menus")
            print(f"\nScreen (first 500 chars):\n{clean[:500]}")

if __name__ == "__main__":
    main()
