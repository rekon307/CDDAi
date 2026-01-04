#!/usr/bin/env python3
"""Test with extensive PTY buffer logging to diagnose pexpect issue."""

import sys
import time
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.cddai.execution.session_manager import SessionManager
from src.cddai.execution.terminal_controller import TerminalController


def hexdump(data: str, max_bytes: int = 256) -> str:
    """Create hexdump of string data."""
    if isinstance(data, str):
        data_bytes = data.encode('utf-8', errors='ignore')
    else:
        data_bytes = data

    data_bytes = data_bytes[:max_bytes]
    lines = []
    for i in range(0, len(data_bytes), 16):
        chunk = data_bytes[i:i+16]
        hex_part = ' '.join(f'{b:02x}' for b in chunk)
        ascii_part = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk)
        lines.append(f"{i:04x}  {hex_part:<48}  {ascii_part}")
    return '\n'.join(lines)


def log_pexpect_state(process, label: str):
    """Log detailed pexpect process state."""
    print(f"\n{'='*80}")
    print(f"📊 PEXPECT STATE: {label}")
    print(f"{'='*80}")

    # Basic process info
    print(f"isalive(): {process.isalive()}")
    print(f"pid: {process.pid}")
    print(f"closed: {process.closed}")
    print(f"exitstatus: {process.exitstatus}")
    print(f"signalstatus: {process.signalstatus}")

    # Buffer info
    before = getattr(process, 'before', None)
    after = getattr(process, 'after', None)
    buffer_attr = getattr(process, 'buffer', None)

    print(f"\nBuffer attributes:")
    print(f"  before type: {type(before)}")
    print(f"  before length: {len(before) if before else 0}")
    print(f"  after: {after}")
    print(f"  buffer: {len(buffer_attr) if buffer_attr else 0} bytes")

    # Show actual content
    if before:
        print(f"\n📄 before content ({len(before)} chars):")
        print(f"  First 200 chars: {repr(before[:200])}")
        print(f"  Last 200 chars: {repr(before[-200:])}")

        print(f"\n🔢 Hexdump of first 256 bytes:")
        print(hexdump(before, 256))

    # Try multiple read methods
    print(f"\n📖 Attempting read_nonblocking()...")
    try:
        chunk = process.read_nonblocking(4096, timeout=0)
        print(f"  ✅ Read {len(chunk)} bytes")
        if chunk:
            print(f"  Content: {repr(chunk[:200])}")
    except Exception as e:
        print(f"  ❌ Failed: {e}")

    print(f"{'='*80}\n")


def main():
    cdda_path = project_root / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "cataclysm"
    session_manager = SessionManager(cdda_path, verify_initial_state=True)
    terminal = TerminalController(cdda_path)

    with session_manager:
        terminal.spawn_game()
        process = terminal.process

        print("⏳ Waiting 2s for initial CDDA output...")
        time.sleep(2)

        log_pexpect_state(process, "After 2s wait")

        # Try pumping pexpect
        print("\n🔄 Pumping pexpect with expect(TIMEOUT, 0.5)...")
        try:
            import pexpect
            process.expect([pexpect.TIMEOUT], timeout=0.5)
        except pexpect.TIMEOUT:
            print("  TIMEOUT (expected)")
        except Exception as e:
            print(f"  Exception: {e}")

        log_pexpect_state(process, "After pexpect pump")

        # Send a keypress
        print("\n⌨️  Sending Space key...")
        terminal.send_keypress(" ")
        time.sleep(1)

        log_pexpect_state(process, "After Space key + 1s")

        # Send more keys
        print("\n⌨️  Sending Enter key...")
        terminal.send_keypress("\n")
        time.sleep(1)

        log_pexpect_state(process, "After Enter key + 1s")

        # Try expect with a pattern
        print("\n🔍 Trying expect with pattern r'.*'...")
        try:
            import pexpect
            idx = process.expect([r'.*', pexpect.TIMEOUT], timeout=2)
            print(f"  Matched index: {idx}")
        except pexpect.TIMEOUT:
            print("  TIMEOUT")
        except Exception as e:
            print(f"  Exception: {e}")

        log_pexpect_state(process, "After expect() with pattern")

        # Final state
        print("\n⏳ Waiting 3s before final state...")
        time.sleep(3)
        log_pexpect_state(process, "Final state after 3s wait")


if __name__ == "__main__":
    main()
