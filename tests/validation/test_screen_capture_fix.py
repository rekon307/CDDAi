#!/usr/bin/env python3
"""Test if screen capture fix resolves menu detection."""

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
        print("⏳ Waiting 3s for CDDA to initialize...")
        time.sleep(3)

        # Capture initial screen (should be main menu or splash)
        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        print(f"\n📸 Initial Screen Capture ({len(clean)} chars):")
        print(f"  Contains 'New Game': {'new game' in clean.lower()}")
        print(f"  Contains 'Load': {'load' in clean.lower()}")
        print(f"  Contains 'Quit': {'quit' in clean.lower()}")

        if 'new game' in clean.lower():
            print("  ✅ Main menu detected immediately!")
        else:
            print("  ⚠️  Might be at splash screen")
            print(f"\n  First 400 chars:\n{clean[:400]}")

        # Test keypress and screen capture
        print("\n⌨️  Sending 'n' key (New Game)...")
        terminal.send_keypress("n")
        time.sleep(2)

        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        print(f"\n📸 After 'n' key ({len(clean)} chars):")
        print(f"  Contains 'world': {'world' in clean.lower()}")
        print(f"  Contains 'character': {'character' in clean.lower()}")
        print(f"  Contains 'random': {'random' in clean.lower()}")

        if any(w in clean.lower() for w in ['world', 'character', 'random']):
            print("  ✅ Screen changed - key was processed!")
        else:
            print("  ❌ Screen unchanged - still an issue")
            print(f"\n  First 400 chars:\n{clean[:400]}")


if __name__ == "__main__":
    main()
