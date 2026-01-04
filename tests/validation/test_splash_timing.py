#!/usr/bin/env python3
"""Test when CDDA splash screen auto-advances to main menu."""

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
        print("🎮 CDDA spawned, capturing screens at different intervals...\n")

        # Capture at 1s, 2s, 3s, 4s, 5s, 6s
        for seconds in [1, 2, 3, 4, 5, 6]:
            time.sleep(1)  # Wait 1 more second
            screen = screen_capture.capture_screen()
            clean = screen_capture.strip_ansi_codes(screen)

            has_new_game = 'new game' in clean.lower()
            has_motd = 'motd' in clean.lower()
            has_load = 'load' in clean.lower()

            status = "📺 MAIN MENU" if has_new_game else "🖼️  SPLASH"

            print(f"⏱️  At {seconds}s: {status} ({len(clean)} chars)")
            print(f"   - New Game: {has_new_game}")
            print(f"   - MOTD: {has_motd}")
            print(f"   - Load: {has_load}")

            if has_new_game and not screen_capture._last_capture.count(has_new_game):
                print(f"   🎉 Main menu appeared between {seconds-1}s and {seconds}s!")
            print()


if __name__ == "__main__":
    main()
