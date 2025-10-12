#!/usr/bin/env python3
"""
CDDA Installation Validation Script (Story 0.1 - AC#10)

Verifies that CDDA installation is complete and executable.
Returns exit code 0 on success, 1 on failure (suitable for CI/CD).

Usage:
    python scripts/validate_cdda.py
"""

import platform
import sys
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CDDA_DIR = PROJECT_ROOT / "cdda"


def validate_cdda() -> bool:
    """Validate CDDA installation. Returns True if valid, False otherwise."""
    errors = []

    # Detect platform
    system = platform.system()
    if system == "Darwin":  # macOS
        # Try multiple possible executable locations (modern macOS builds vary)
        possible_executables = [
            CDDA_DIR / "Cataclysm.app" / "Contents" / "Resources" / "cataclysm",
            CDDA_DIR / "Cataclysm.app" / "Contents" / "MacOS" / "cataclysm-tiles",
            CDDA_DIR / "Cataclysm.app" / "Contents" / "MacOS" / "cataclysm",
        ]
        executable = None
        for exe in possible_executables:
            if exe.exists():
                executable = exe
                break
        data_dir = CDDA_DIR / "Cataclysm.app" / "Contents" / "Resources" / "data"
    elif system == "Linux":
        executable = CDDA_DIR / "cataclysm-tiles"
        data_dir = CDDA_DIR / "data"
    else:
        errors.append(f"Unsupported platform: {system}")
        return False

    # Check 1: CDDA directory exists
    if not CDDA_DIR.exists():
        errors.append(f"CDDA directory not found: {CDDA_DIR}")
        errors.append("  → Run: python scripts/setup_cdda.py")
        print_errors(errors)
        return False

    # Check 2: Executable exists
    if not executable:
        errors.append("CDDA executable not found in any expected location")
        errors.append("  → Run: python scripts/setup_cdda.py --force")
    elif not executable.exists():
        errors.append(f"CDDA executable not found: {executable}")
        errors.append("  → Run: python scripts/setup_cdda.py --force")

    # Check 3: Executable is a file
    if executable and executable.exists() and not executable.is_file():
        errors.append(f"CDDA executable is not a file: {executable}")

    # Check 4: Executable has execute permissions
    if executable and executable.exists() and executable.is_file():
        if not (executable.stat().st_mode & 0o111):
            errors.append(f"CDDA executable is not executable: {executable}")
            errors.append(f"  → Run: chmod +x {executable}")

    # Check 5: Data directory exists
    if not data_dir.exists():
        errors.append(f"CDDA data directory not found: {data_dir}")

    # Check 6: JSON data files exist
    if data_dir.exists():
        json_dir = data_dir / "json"
        if not json_dir.exists():
            errors.append(f"CDDA JSON directory not found: {json_dir}")
        elif not list(json_dir.glob("**/*.json")):
            errors.append(f"No JSON files found in: {json_dir}")

    # Report results
    if errors:
        print_errors(errors)
        return False

    # Success
    print("✓ CDDA installation is valid")
    print(f"  Executable: {executable}")
    print(f"  Data directory: {data_dir}")
    return True


def print_errors(errors: list[str]) -> None:
    """Print validation errors."""
    print("✗ CDDA validation failed:", file=sys.stderr)
    for error in errors:
        print(f"  {error}", file=sys.stderr)


def main() -> None:
    """Main validation entry point."""
    is_valid = validate_cdda()
    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
