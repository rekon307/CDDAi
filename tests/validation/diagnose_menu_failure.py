#!/usr/bin/env python3
"""
Diagnostic script to capture actual CDDA screen content during navigation.
This will help us understand why menu detection is failing.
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

def save_screen_dump(content: str, filename: str):
    """Save screen content to file for analysis."""
    dump_path = Path("logs/screen_dumps")
    dump_path.mkdir(exist_ok=True)

    filepath = dump_path / filename
    with open(filepath, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write(f"SCREEN DUMP: {filename}\n")
        f.write("=" * 80 + "\n")
        f.write(f"Length: {len(content)} characters\n")
        f.write("=" * 80 + "\n")
        f.write(content)
        f.write("\n" + "=" * 80 + "\n")

        # Also show hex dump of first 500 chars to see control sequences
        f.write("\nHEX DUMP (first 500 chars):\n")
        f.write("=" * 80 + "\n")
        for i in range(0, min(500, len(content)), 16):
            chunk = content[i:i+16]
            hex_str = ' '.join(f'{ord(c):02x}' for c in chunk)
            ascii_str = ''.join(c if 32 <= ord(c) < 127 else '.' for c in chunk)
            f.write(f"{i:04x}  {hex_str:<48}  {ascii_str}\n")

    print(f"   Saved to: {filepath}")
    return str(filepath)

def analyze_screen_for_patterns(content: str, dump_file: str):
    """Analyze screen content for expected menu patterns."""
    print("\n   PATTERN ANALYSIS:")
    print("   " + "-" * 60)

    content_lower = content.lower()

    patterns = {
        "new game": "new game" in content_lower,
        "load game": "load game" in content_lower,
        "play now": "play now" in content_lower,
        "custom character": "custom character" in content_lower,
        "random character": "random character" in content_lower,
        "motd": "motd" in content_lower,
        "tutorial": "tutorial" in content_lower,
        "settings": "settings" in content_lower,
        "quit": "quit" in content_lower,
        "[": "[" in content,  # Menu brackets
        "]": "]" in content,
    }

    found_any = False
    for pattern, found in patterns.items():
        status = "✓ FOUND" if found else "✗ NOT FOUND"
        print(f"   {status}: '{pattern}'")
        if found:
            found_any = True

    print("   " + "-" * 60)
    print(f"   First 300 chars: {content[:300]}")
    print("   " + "-" * 60)

    if not found_any:
        print("   ⚠️  WARNING: No expected menu patterns found!")
        print(f"   ⚠️  Screen may be stuck or showing unexpected content")
        print(f"   ⚠️  Check {dump_file} for full content")

def main():
    print("=" * 80)
    print("MENU NAVIGATION DIAGNOSTIC TOOL")
    print("=" * 80)
    print("\nThis script will:")
    print("1. Spawn CDDA")
    print("2. Capture screen content at multiple stages")
    print("3. Show what menu_navigator._detect_menu_state() returns")
    print("4. Save dumps for analysis")
    print()

    cdda_path = "/Users/rek/MAIN/1. Projects/CDDAi/cdda/Cataclysm.app/Contents/Resources/cataclysm"

    try:
        # Initialize components
        print("Initializing TerminalController...")
        controller = TerminalController(cdda_path)
        controller.spawn_game()

        print("Initializing ScreenCapture...")
        screen_capture = ScreenCapture(controller)

        print("Initializing MenuNavigator...")
        navigator = MenuNavigator(controller, screen_capture)

        # Stage 1: Initial screen (right after spawn)
        print("\n" + "=" * 80)
        print("STAGE 1: Initial Screen (7 seconds after spawn)")
        print("=" * 80)
        time.sleep(7)  # Match the initialization wait in menu_navigator

        screen1 = screen_capture.capture_screen()
        state1 = navigator._detect_menu_state(screen1)
        dump1 = save_screen_dump(screen1, "stage1_initial.txt")

        print(f"\n   Detected State: '{state1}'")
        print(f"   Screen Length: {len(screen1)} chars")
        analyze_screen_for_patterns(screen1, dump1)

        # Stage 2: After pressing 'n' (New Game)
        print("\n" + "=" * 80)
        print("STAGE 2: After pressing 'n' (New Game)")
        print("=" * 80)
        controller.send_keypress('n')
        time.sleep(2.5)  # Match the loop delay in navigate_to_gameplay

        screen2 = screen_capture.capture_screen()
        state2 = navigator._detect_menu_state(screen2)
        dump2 = save_screen_dump(screen2, "stage2_after_n.txt")

        print(f"\n   Detected State: '{state2}'")
        print(f"   Screen Length: {len(screen2)} chars")
        print(f"   Screen Changed: {screen1 != screen2}")
        analyze_screen_for_patterns(screen2, dump2)

        # Stage 3: After pressing Enter
        print("\n" + "=" * 80)
        print("STAGE 3: After pressing Enter")
        print("=" * 80)
        controller.send_keypress('\n')
        time.sleep(2.5)

        screen3 = screen_capture.capture_screen()
        state3 = navigator._detect_menu_state(screen3)
        dump3 = save_screen_dump(screen3, "stage3_after_enter.txt")

        print(f"\n   Detected State: '{state3}'")
        print(f"   Screen Length: {len(screen3)} chars")
        print(f"   Screen Changed: {screen2 != screen3}")
        analyze_screen_for_patterns(screen3, dump3)

        # Stage 4: Quick start sequence
        print("\n" + "=" * 80)
        print("STAGE 4: After quick_start sequence (Down, Down, Enter, Enter)")
        print("=" * 80)

        # Execute quick start keys
        for key_desc, key in [("Down Arrow #1", "KEY_DOWN"),
                               ("Down Arrow #2", "KEY_DOWN"),
                               ("Enter #1", "\n"),
                               ("Enter #2", "\n")]:
            print(f"   Sending: {key_desc}")
            controller.send_keypress(key)
            time.sleep(1.0)

        time.sleep(2.5)
        screen4 = screen_capture.capture_screen()
        state4 = navigator._detect_menu_state(screen4)
        dump4 = save_screen_dump(screen4, "stage4_after_quickstart.txt")

        print(f"\n   Detected State: '{state4}'")
        print(f"   Screen Length: {len(screen4)} chars")
        print(f"   Screen Changed: {screen3 != screen4}")
        analyze_screen_for_patterns(screen4, dump4)

        # Summary
        print("\n" + "=" * 80)
        print("DIAGNOSTIC SUMMARY")
        print("=" * 80)
        print(f"Stage 1 (Initial):        {state1}")
        print(f"Stage 2 (After 'n'):      {state2}")
        print(f"Stage 3 (After Enter):    {state3}")
        print(f"Stage 4 (After Quickstart): {state4}")
        print("\nAll screen dumps saved to: logs/screen_dumps/")
        print("\nNext steps:")
        print("1. Review the screen dump files")
        print("2. Compare actual content against expected patterns")
        print("3. Update menu_navigator.py detection logic if needed")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        if 'controller' in locals():
            print("\nClosing CDDA...")
            controller.close()

    return 0

if __name__ == "__main__":
    exit(main())
