#!/usr/bin/env python3
"""Debug script to capture and display actual screen content from CDDA."""

import logging
import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.perception.screen_capture import ScreenCapture

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """Capture and print screen content."""
    session_manager = SessionManager()
    session_manager.start_session()

    screen_capture = ScreenCapture(session_manager.controller)

    logger.info("Waiting 6 seconds for CDDA to load...")
    time.sleep(6)

    # Capture initial screen
    raw_screen = session_manager.controller.process.before if hasattr(session_manager.controller, 'process') else ""
    clean_screen = screen_capture.capture_screen()
    stripped_screen = screen_capture.strip_ansi_codes(clean_screen)

    print("=" * 80)
    print("RAW SCREEN CONTENT (first 500 chars):")
    print("=" * 80)
    print(repr(raw_screen[:500] if isinstance(raw_screen, str) else str(raw_screen)[:500]))
    print()

    print("=" * 80)
    print("CLEAN SCREEN CONTENT (first 1000 chars):")
    print("=" * 80)
    print(clean_screen[:1000])
    print()

    print("=" * 80)
    print("STRIPPED SCREEN CONTENT (first 1000 chars):")
    print("=" * 80)
    print(stripped_screen[:1000])
    print()

    print("=" * 80)
    print("SEARCH RESULTS:")
    print("=" * 80)
    searches = ["new game", "load game", "main menu", "play now", "motd", "quit"]
    for term in searches:
        found = term in stripped_screen.lower()
        print(f"  '{term}': {'✅ FOUND' if found else '❌ NOT FOUND'}")

    session_manager.end_session()
    return 0

if __name__ == "__main__":
    sys.exit(main())
