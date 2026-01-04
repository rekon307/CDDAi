#!/usr/bin/env python3
"""Quick test to verify CDDA stays alive with TERM fix."""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cddai.config import get_cdda_executable_path
from cddai.execution.terminal_controller import TerminalController

def main():
    print("Testing CDDA spawn with TERM fix...")

    cdda_path = get_cdda_executable_path()
    terminal = TerminalController(cdda_path)

    try:
        terminal.spawn_game()
        print("✓ CDDA spawned successfully")

        # Wait and check if it's still alive
        for i in range(5):
            time.sleep(1)
            if terminal.is_alive():
                print(f"✓ Second {i+1}: CDDA still alive")
            else:
                print(f"✗ Second {i+1}: CDDA died")
                print(f"Exit status: {terminal.get_exit_status()}")
                return 1

        print("\n✓ SUCCESS: CDDA stayed alive for 5 seconds!")
        print("The TERM fix is working correctly.")

        terminal.close()
        return 0

    except Exception as exc:
        print(f"✗ FAILED: {exc}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
