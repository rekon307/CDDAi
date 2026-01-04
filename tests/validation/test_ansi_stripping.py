#!/usr/bin/env python3
"""
Test if ANSI stripping affects menu detection.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.execution.menu_navigator import MenuNavigator
from src.cddai.perception.screen_capture import ScreenCapture
import time

def main():
    print("=" * 80)
    print("TESTING ANSI STRIPPING IMPACT ON MENU DETECTION")
    print("=" * 80)

    cdda_path = "/Users/rek/MAIN/1. Projects/CDDAi/cdda/Cataclysm.app/Contents/Resources/cataclysm"

    try:
        # Initialize
        print("\nInitializing...")
        controller = TerminalController(cdda_path)
        controller.spawn_game()

        screen_capture = ScreenCapture(controller)
        navigator = MenuNavigator(controller, screen_capture)

        # Wait for CDDA to load
        print("Waiting 7 seconds for CDDA to initialize...")
        time.sleep(7)

        # Capture screen
        print("\nCapturing screen...")
        screen_raw = screen_capture.capture_screen()
        screen_clean = screen_capture.strip_ansi_codes(screen_raw)

        print(f"Raw screen length: {len(screen_raw)} chars")
        print(f"Clean screen length: {len(screen_clean)} chars")
        print(f"Difference: {len(screen_raw) - len(screen_clean)} chars (ANSI codes)")

        # Test detection on both
        print("\n" + "=" * 80)
        print("DETECTION TEST")
        print("=" * 80)

        state_raw = navigator._detect_menu_state(screen_raw)
        state_clean = navigator._detect_menu_state(screen_clean)

        print(f"\nRaw screen detection:   '{state_raw}'")
        print(f"Clean screen detection: '{state_clean}'")
        print(f"\nDetection matches: {state_raw == state_clean}")

        # Check for key patterns in both
        print("\n" + "=" * 80)
        print("PATTERN CHECK")
        print("=" * 80)

        patterns = ["new game", "load game", "play now", "custom character"]

        print("\nIn RAW screen:")
        for pattern in patterns:
            found = pattern in screen_raw.lower()
            print(f"  '{pattern}': {'✓ FOUND' if found else '✗ NOT FOUND'}")

        print("\nIn CLEAN screen:")
        for pattern in patterns:
            found = pattern in screen_clean.lower()
            print(f"  '{pattern}': {'✓ FOUND' if found else '✗ NOT FOUND'}")

        # Show first 500 chars of each
        print("\n" + "=" * 80)
        print("CONTENT COMPARISON (first 300 chars)")
        print("=" * 80)

        print("\nRAW:")
        print(screen_raw[:300])

        print("\nCLEAN:")
        print(screen_clean[:300])

        # Save both for inspection
        Path("logs/ansi_test").mkdir(parents=True, exist_ok=True)
        with open("logs/ansi_test/screen_raw.txt", 'w') as f:
            f.write(screen_raw)
        with open("logs/ansi_test/screen_clean.txt", 'w') as f:
            f.write(screen_clean)

        print("\n" + "=" * 80)
        print(f"Saved to:")
        print(f"  logs/ansi_test/screen_raw.txt")
        print(f"  logs/ansi_test/screen_clean.txt")
        print("=" * 80)

        return 0

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        if 'controller' in locals():
            print("\nClosing CDDA...")
            controller.close()

if __name__ == "__main__":
    exit(main())
