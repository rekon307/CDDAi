#!/usr/bin/env python3
"""Examine actual screen content in detail."""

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
        print("⏳ Waiting 4s for CDDA...")
        time.sleep(4)

        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        print(f"\n📄 Full Screen Content ({len(clean)} chars):")
        print("="*80)
        print(clean)
        print("="*80)

        print(f"\n🔍 Searching for menu indicators:")
        indicators = ["motd", "new game", "load", "world", "tutorial", "settings", "help", "credits", "quit"]
        for indicator in indicators:
            if indicator in clean.lower():
                # Find position and show context
                idx = clean.lower().index(indicator)
                context_start = max(0, idx - 20)
                context_end = min(len(clean), idx + len(indicator) + 20)
                context = clean[context_start:context_end]
                print(f"  ✓ '{indicator}' found at pos {idx}: ...{context}...")


if __name__ == "__main__":
    main()
