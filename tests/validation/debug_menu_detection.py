#!/usr/bin/env python3
"""Debug script to capture CDDA screen content and test menu detection."""

import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.perception.screen_capture import ScreenCapture
from src.cddai.execution.menu_navigator import MenuNavigator

def main():
    """Capture screen content at various stages of menu navigation."""
    cdda_path = project_root / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "cataclysm"

    if not cdda_path.exists():
        print(f"Error: CDDA not found at {cdda_path}")
        return

    print(f"Starting CDDA from: {cdda_path}")

    # Initialize components
    session_manager = SessionManager(cdda_path, verify_initial_state=True)
    terminal = TerminalController(cdda_path)
    screen_capture = ScreenCapture(terminal)
    menu_nav = MenuNavigator(terminal, screen_capture)

    with session_manager:
        terminal.spawn_game()
        time.sleep(3)

        print("\n" + "="*80)
        print("CAPTURING MAIN MENU SCREEN")
        print("="*80)

        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)
        print(f"\nRaw screen length: {len(screen)} chars")
        print(f"Clean screen length: {len(clean)} chars")
        print(f"\nFirst 500 chars of clean screen:")
        print("-"*80)
        print(clean[:500])
        print("-"*80)

        print(f"\nMenu detection result: {menu_nav._detect_menu_state(clean)}")
        print(f"Is gameplay: {menu_nav._is_gameplay_screen(clean)}")

        # Send quick start sequence
        print("\n" + "="*80)
        print("SENDING QUICK START SEQUENCE")
        print("="*80)

        quick_start_sequence = ["n", "\n", "!", "s", "\n"]
        for i, key in enumerate(quick_start_sequence):
            print(f"Sending key {i+1}/{len(quick_start_sequence)}: {repr(key)}")
            terminal.send_keypress(key)
            time.sleep(1.5)

        # Wait and capture after sequence
        time.sleep(4)

        print("\n" + "="*80)
        print("CAPTURING SCREEN AFTER QUICK START SEQUENCE")
        print("="*80)

        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)
        print(f"\nRaw screen length: {len(screen)} chars")
        print(f"Clean screen length: {len(clean)} chars")
        print(f"\nFirst 1000 chars of clean screen:")
        print("-"*80)
        print(clean[:1000])
        print("-"*80)

        print(f"\nMenu detection result: {menu_nav._detect_menu_state(clean)}")
        print(f"Is gameplay: {menu_nav._is_gameplay_screen(clean)}")

        # Check for specific keywords
        print("\n" + "="*80)
        print("KEYWORD ANALYSIS")
        print("="*80)

        keywords = {
            "health": "health" in clean.lower(),
            "thirst": "thirst" in clean.lower(),
            "hunger": "hunger" in clean.lower(),
            "fatigue": "fatigue" in clean.lower(),
            "turn": "turn" in clean.lower(),
            "new game": "new game" in clean.lower(),
            "load game": "load game" in clean.lower(),
            "world": "world" in clean.lower(),
            "character": "character" in clean.lower(),
        }

        for kw, found in keywords.items():
            print(f"  {kw:15s}: {'FOUND' if found else 'not found'}")

        print("\n" + "="*80)
        print("FULL CLEAN SCREEN CONTENT")
        print("="*80)
        print(clean)
        print("="*80)

    print("\nDone.")

if __name__ == "__main__":
    main()
