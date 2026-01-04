#!/usr/bin/env python3
"""Detailed navigation test with screen content output."""

import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.execution.terminal_controller import TerminalController
from src.cddai.perception.screen_capture import ScreenCapture


def show_screen_summary(screen: str, label: str):
    """Show summary of screen content."""
    clean = screen.replace('\x1b', '').replace('[', '').replace('(', '').replace('0', '').replace('B', '')
    lines = [l.strip() for l in clean.split('\n') if l.strip()]

    print(f"\n{'='*80}")
    print(f"📺 {label}")
    print(f"{'='*80}")
    print(f"Length: {len(clean)} chars, {len(lines)} non-empty lines")

    # Show first and last few lines
    print("\nFirst 5 lines:")
    for line in lines[:5]:
        print(f"  {line[:70]}")

    print("\nLast 5 lines:")
    for line in lines[-5:]:
        print(f"  {line[:70]}")

    # Check for key indicators
    indicators = {
        'Main Menu': 'new game' in clean.lower(),
        'World Select': 'world' in clean.lower() and 'select' in clean.lower(),
        'Character Menu': ('custom' in clean.lower() or 'random' in clean.lower()) and 'character' in clean.lower(),
        'Gameplay': 'health:' in clean.lower() or 'stamina:' in clean.lower()
    }

    print("\nDetected screens:")
    for name, detected in indicators.items():
        print(f"  {name}: {'✓' if detected else '✗'}")


def main():
    cdda_path = project_root / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "cataclysm"
    session_manager = SessionManager(cdda_path, verify_initial_state=True)
    terminal = TerminalController(cdda_path)
    screen_capture = ScreenCapture(terminal)

    with session_manager:
        terminal.spawn_game()
        print("⏳ Waiting 4s for CDDA...")
        time.sleep(4)

        # Initial screen
        screen = screen_capture.capture_screen()
        show_screen_summary(screen, "Initial Screen (after 4s)")

        # Send 'n' for New Game
        print("\n⌨️  Pressing 'n' (New Game)...")
        terminal.send_keypress("n")
        time.sleep(2)

        screen = screen_capture.capture_screen()
        show_screen_summary(screen, "After 'n' key (2s later)")

        # Send Enter to select default world
        print("\n⌨️  Pressing Enter (Select World)...")
        terminal.send_keypress("\n")
        time.sleep(2)

        screen = screen_capture.capture_screen()
        show_screen_summary(screen, "After Enter key (2s later)")


if __name__ == "__main__":
    main()
