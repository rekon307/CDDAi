#!/usr/bin/env python3
"""
Test just the quick_start_new_game() method to see exactly where it fails.
"""

import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.execution.menu_navigator import MenuNavigator
from src.cddai.perception.screen_capture import ScreenCapture

def save_screen(content: str, filename: str):
    """Save screen to file."""
    dump_path = Path("logs/quick_start_test")
    dump_path.mkdir(parents=True, exist_ok=True)

    with open(dump_path / filename, 'w') as f:
        f.write(content)
    print(f"   Saved: {dump_path / filename}")

def main():
    print("=" * 80)
    print("TESTING quick_start_new_game() METHOD")
    print("=" * 80)

    cdda_path = "/Users/rek/MAIN/1. Projects/CDDAi/cdda/Cataclysm.app/Contents/Resources/cataclysm"

    try:
        # Initialize components
        print("\n1. Initializing components...")
        controller = TerminalController(cdda_path)
        controller.spawn_game()

        screen_capture = ScreenCapture(controller)

        # Wait 3 seconds like test harness does
        print("2. Waiting 3 seconds (matching test harness)...")
        time.sleep(3)

        # Capture screen BEFORE quick_start
        print("\n3. Capturing screen BEFORE quick_start...")
        screen_before = screen_capture.capture_screen()
        save_screen(screen_before, "before_quick_start.txt")
        print(f"   Screen length: {len(screen_before)} chars")

        # Create navigator and call quick_start
        print("\n4. Creating MenuNavigator and calling quick_start_new_game()...")
        navigator = MenuNavigator(controller, screen_capture)

        # Call quick_start
        success = navigator.quick_start_new_game()

        print(f"\n5. quick_start_new_game() returned: {success}")

        # Capture screen AFTER quick_start
        print("\n6. Capturing screen AFTER quick_start...")
        screen_after = screen_capture.capture_screen()
        save_screen(screen_after, "after_quick_start.txt")
        print(f"   Screen length: {len(screen_after)} chars")
        print(f"   Screen changed: {screen_before != screen_after}")

        # Detect final state
        final_state = navigator._detect_menu_state(screen_after)
        print(f"\n7. Final state: '{final_state}'")

        # Check for gameplay indicators
        screen_lower = screen_after.lower()
        print(f"\n8. Gameplay indicator check:")
        print(f"   'health:' found: {'health:' in screen_lower}")
        print(f"   'thirst:' found: {'thirst:' in screen_lower}")
        print(f"   'hunger:' found: {'hunger:' in screen_lower}")
        print(f"   'turn:' found: {'turn:' in screen_lower}")

        # Check for menu indicators
        print(f"\n9. Menu indicator check:")
        print(f"   'new game' found: {'new game' in screen_lower}")
        print(f"   'play now' found: {'play now' in screen_lower}")
        print(f"   'character' found: {'character' in screen_lower}")

        print(f"\n10. First 500 chars of final screen:")
        print("   " + "-" * 60)
        print(f"   {screen_after[:500]}")
        print("   " + "-" * 60)

        return 0 if success else 1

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
