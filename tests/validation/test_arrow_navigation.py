#!/usr/bin/env python3
"""Test the new arrow-key based menu navigation."""

import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.perception.screen_capture import ScreenCapture

def main():
    """Test arrow-key navigation sequence."""
    cdda_path = project_root / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "cataclysm"

    if not cdda_path.exists():
        print(f"Error: CDDA not found at {cdda_path}")
        return

    print(f"Starting CDDA from: {cdda_path}")

    # Initialize components
    session_manager = SessionManager(cdda_path, verify_initial_state=True)
    terminal = TerminalController(cdda_path)
    screen_capture = ScreenCapture(terminal)

    with session_manager:
        terminal.spawn_game()
        time.sleep(3)

        # Test the arrow navigation sequence
        test_sequence = [
            ("n", "New game"),
            ("\n", "Select world"),
            ("Down Arrow", "Navigate down to Random Character"),
            ("Down Arrow", "Navigate down to Play Now!"),
            ("\n", "Select Play Now!"),
            ("\n", "Confirm any prompts"),
        ]

        print("\n" + "="*80)
        print("TESTING ARROW-KEY NAVIGATION SEQUENCE")
        print("="*80)

        for i, (key, description) in enumerate(test_sequence, 1):
            print(f"\n[{i}/{len(test_sequence)}] {description}")
            print(f"  Sending: {repr(key)}")
            result = terminal.send_keypress(key)
            print(f"  Result: {'✓ Sent' if result else '✗ Failed'}")
            time.sleep(1.5)

        # Wait for game to finish loading
        print("\nWaiting for game to load...")
        time.sleep(4)

        # Check if we reached gameplay
        screen = screen_capture.capture_screen()
        clean = screen_capture.strip_ansi_codes(screen)

        print("\n" + "="*80)
        print("FINAL SCREEN CHECK")
        print("="*80)

        # Check for gameplay indicators
        gameplay_keywords = ["health", "thirst", "hunger", "fatigue", "turn"]
        found = {kw: kw in clean.lower() for kw in gameplay_keywords}

        print("\nGameplay indicators:")
        for kw, is_found in found.items():
            print(f"  {kw:10s}: {'✓ FOUND' if is_found else '✗ not found'}")

        success = sum(found.values()) >= 2

        print("\n" + "="*80)
        if success:
            print("✅ SUCCESS! Detected gameplay screen")
        else:
            print("❌ FAILED - Not detecting gameplay")
            print("\nFirst 500 chars of screen:")
            print("-"*80)
            print(clean[:500])
            print("-"*80)
        print("="*80)

    print("\nDone.")

if __name__ == "__main__":
    main()
