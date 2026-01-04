#!/usr/bin/env python3
"""Test menu navigation with longer delays."""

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
        print("⏳ Waiting 5s for CDDA to initialize...")
        time.sleep(5)

        # Capture initial screen
        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)
        print(f"\n📸 Initial screen: {len(clean)} chars")
        print(f"Contains 'New Game': {'new game' in clean.lower()}")

        # Send sequence with 3s delays
        sequence = [
            ("n", "New Game"),
            ("\n", "Select World"),
            ("Down Arrow", "Down to Random"),
            ("Down Arrow", "Down to Play Now!"),
            ("\n", "Select Play Now!"),
        ]

        for key, desc in sequence:
            print(f"\n🔹 {desc} - sending {repr(key)}")
            terminal.send_keypress(key)
            time.sleep(3)  # 3 second delay

            # Capture screen after each key
            screen = screen_capture.capture_screen()
            clean = screen_capture.strip_ansi_codes(screen)
            print(f"   Screen size: {len(clean)} chars")

            # Check for gameplay indicators
            if any(word in clean.lower() for word in ["health:", "thirst:", "hunger:"]):
                print("   ✅ GAMEPLAY DETECTED!")
                break

        # Final check
        print("\n⏳ Waiting 5s for final screen...")
        time.sleep(5)
        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        gameplay_found = any(word in clean.lower() for word in ["health:", "thirst:", "hunger:", "turn:"])
        print(f"\n{'✅ SUCCESS' if gameplay_found else '❌ FAILED'} - Gameplay {'detected' if gameplay_found else 'not detected'}")

        if not gameplay_found:
            print("\nScreen content (first 800 chars):")
            print("-"*80)
            print(clean[:800])
            print("-"*80)

if __name__ == "__main__":
    main()
