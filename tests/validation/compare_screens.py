#!/usr/bin/env python3
"""Compare screens before and after pressing 'n' key."""

import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.perception.screen_capture import ScreenCapture

def main():
    sm = SessionManager()
    sm.start_session()
    sc = ScreenCapture(sm.controller)

    # Wait for menu
    print("Waiting 7s for menu to load...")
    time.sleep(7)

    # Capture before
    screen1 = sc.capture_screen()

    # Send n key
    print("Sending 'n' key...")
    sm.controller.send_keypress('n')
    time.sleep(3)

    # Capture after
    screen2 = sc.capture_screen()

    print("=" * 80)
    print("SCREEN 1 (MAIN MENU) - Last 500 chars:")
    print("=" * 80)
    print(screen1[-500:])
    print()

    print("=" * 80)
    print("SCREEN 2 (AFTER 'n') - Last 500 chars:")
    print("=" * 80)
    print(screen2[-500:])
    print()

    # Find differences
    print("=" * 80)
    print("UNIQUE TO SCREEN 1:")
    print("=" * 80)
    lines1 = set(screen1.split('\n'))
    lines2 = set(screen2.split('\n'))
    for line in sorted(lines1 - lines2):
        if line.strip():
            print(f"  {line[:80]}")

    print()
    print("=" * 80)
    print("UNIQUE TO SCREEN 2:")
    print("=" * 80)
    for line in sorted(lines2 - lines1):
        if line.strip():
            print(f"  {line[:80]}")

    sm.end_session()
    return 0

if __name__ == "__main__":
    sys.exit(main())
