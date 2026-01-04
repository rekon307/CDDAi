#!/usr/bin/env python3
"""
Run quick_start with DEBUG logging to see what screen content causes 'unknown' state.
"""

import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Set DEBUG logging BEFORE importing cdda modules
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.execution.menu_navigator import MenuNavigator
from src.cddai.perception.screen_capture import ScreenCapture
import time

def main():
    print("=" * 80)
    print("DEBUG UNKNOWN STATE - With full DEBUG logging")
    print("=" * 80)

    cdda_path = "/Users/rek/MAIN/1. Projects/CDDAi/cdda/Cataclysm.app/Contents/Resources/cataclysm"

    try:
        controller = TerminalController(cdda_path)
        controller.spawn_game()

        screen_capture = ScreenCapture(controller)

        # Wait 3s like test harness
        time.sleep(3)

        # Create navigator and call quick_start
        navigator = MenuNavigator(controller, screen_capture)

        print("\n" + "=" * 80)
        print("Calling quick_start_new_game()...")
        print("=" * 80)
        print("(Watch for DEBUG messages showing 'No menu patterns matched' below)\n")

        # This will timeout, but we'll see the DEBUG output showing what causes "unknown"
        success = navigator.quick_start_new_game()

        print(f"\nResult: {success}")
        return 0 if success else 1

    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        return 1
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
