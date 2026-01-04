#!/usr/bin/env python3
"""
Quick validation test for screen capture buffer fix.

Tests that pexpect buffer updates properly after increasing _CHECK_INTERVAL_SECONDS from 10ms to 100ms.
"""

import logging
import sys
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.perception.screen_capture import ScreenCapture

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Run screen capture validation test."""
    logger.info("=" * 80)
    logger.info("SCREEN CAPTURE FIX VALIDATION TEST")
    logger.info("=" * 80)
    logger.info("Testing: _CHECK_INTERVAL_SECONDS increased from 10ms to 100ms")
    logger.info("")

    # Initialize components
    session_manager = SessionManager()
    session_manager.start_session()

    terminal = session_manager.controller
    screen_capture = ScreenCapture(terminal)

    logger.info("Waiting 5 seconds for CDDA splash screen...")
    time.sleep(5)

    # Capture initial screen
    logger.info("Capturing initial screen...")
    initial_screen = screen_capture.capture_screen()
    initial_size = len(initial_screen)
    logger.info(f"Initial screen size: {initial_size} chars")

    # Check if we're stuck at 1943 chars (splash screen)
    if initial_size == 1943:
        logger.warning("⚠️  Still showing splash screen (1943 chars)")
    else:
        logger.info(f"✓ Screen size changed from 1943 to {initial_size} chars")

    # Send 'n' key to navigate
    logger.info("")
    logger.info("Sending 'n' key to open New Game menu...")
    terminal.send_keypress('n')
    time.sleep(2)

    # Capture after keypress
    logger.info("Capturing screen after keypress...")
    after_key_screen = screen_capture.capture_screen()
    after_key_size = len(after_key_screen)
    logger.info(f"After 'n' key screen size: {after_key_size} chars")

    # Check if screen changed
    logger.info("")
    logger.info("=" * 80)
    logger.info("RESULTS:")
    logger.info("=" * 80)

    if initial_screen == after_key_screen:
        logger.error("❌ FAILED: Screen did not change after keypress")
        logger.error(f"   Both captures are {initial_size} chars")
        success = False
    else:
        logger.info("✅ SUCCESS: Screen changed after keypress")
        logger.info(f"   Initial: {initial_size} chars → After: {after_key_size} chars")
        success = True

    # Check for menu indicators
    if "new game" in after_key_screen.lower() or "play now" in after_key_screen.lower():
        logger.info("✅ Menu indicators found in captured screen")
    else:
        logger.warning("⚠️  No menu indicators found (may need more wait time)")

    # Cleanup
    logger.info("")
    logger.info("Cleaning up...")
    session_manager.end_session()

    logger.info("=" * 80)
    if success:
        logger.info("VALIDATION: PASSED ✅")
    else:
        logger.error("VALIDATION: FAILED ❌")
    logger.info("=" * 80)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
