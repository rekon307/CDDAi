#!/usr/bin/env python3
"""
CDDA Distribution Setup Script (Story 0.1)

Automates download and setup of Cataclysm: Dark Days Ahead (CDDA) for CDDAi project.
Supports macOS (pre-built binary download) and Linux (build from source).

Usage:
    python scripts/setup_cdda.py [--force]

Options:
    --force    Force re-download/rebuild even if CDDA already exists
"""

import argparse
import platform
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

# CDDA Release Configuration
CDDA_VERSION = "0.H"  # Stable release: Herbert
CDDA_RELEASES_URL = "https://github.com/CleverRaven/Cataclysm-DDA/releases"
CDDA_LINUX_REPO = "https://github.com/CleverRaven/Cataclysm-DDA.git"

# Common CDDA installation locations
COMMON_MACOS_LOCATIONS = [
    Path("/Applications/Cataclysm.app"),
    Path.home() / "Applications" / "Cataclysm.app",
]

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CDDA_DIR = PROJECT_ROOT / "cdda"


def print_status(message: str, prefix: str = "→") -> None:
    """Print status message with prefix."""
    print(f"{prefix} {message}")


def print_error(message: str) -> None:
    """Print error message and exit."""
    print(f"✗ ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def check_cdda_installed() -> bool:
    """Check if CDDA is already installed."""
    if not CDDA_DIR.exists():
        return False

    # Check for macOS app bundle or Linux executable
    macos_executable = CDDA_DIR / "Cataclysm.app" / "Contents" / "MacOS" / "cataclysm-tiles"
    linux_executable = CDDA_DIR / "cataclysm-tiles"

    return macos_executable.exists() or linux_executable.exists()


def download_file(url: str, dest: Path, description: str) -> None:
    """Download file with progress indication."""
    print_status(f"Downloading {description}...")
    print_status(f"  URL: {url}", prefix="  ")

    try:
        def report_progress(block_num, block_size, total_size):
            if total_size > 0:
                percent = min(100, block_num * block_size * 100 // total_size)
                mb_downloaded = block_num * block_size / (1024 * 1024)
                mb_total = total_size / (1024 * 1024)
                print(f"\r  Progress: {percent}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)", end="")

        urllib.request.urlretrieve(url, dest, reporthook=report_progress)
        print()  # New line after progress
        print_status(f"Downloaded to: {dest}", prefix="  ✓")
    except Exception as exc:
        print_error(f"Failed to download {description}: {exc}")


def find_existing_cdda_macos() -> Path | None:
    """Find existing CDDA installation on macOS."""
    for location in COMMON_MACOS_LOCATIONS:
        if location.exists():
            # Try multiple possible executable locations
            possible_executables = [
                location / "Contents" / "Resources" / "cataclysm",  # Modern macOS builds
                location / "Contents" / "MacOS" / "cataclysm-tiles",  # Older builds
                location / "Contents" / "MacOS" / "cataclysm",  # Alternative location
            ]
            for executable in possible_executables:
                if executable.exists():
                    return location
    return None


def setup_macos() -> None:
    """Setup CDDA on macOS by finding existing installation or providing download instructions."""
    print_status("Setting up CDDA for macOS...")

    # Check for existing CDDA installation
    existing_cdda = find_existing_cdda_macos()

    if existing_cdda:
        print_status(f"Found existing CDDA installation: {existing_cdda}", prefix="  ✓")
        print_status("Copying to project directory...")

        CDDA_DIR.mkdir(parents=True, exist_ok=True)
        app_dest = CDDA_DIR / "Cataclysm.app"

        try:
            shutil.copytree(existing_cdda, app_dest, dirs_exist_ok=True)
            print_status(f"Copied to: {app_dest}", prefix="  ✓")
        except Exception as exc:
            print_error(f"Failed to copy CDDA: {exc}")
    else:
        # No existing installation - provide manual download instructions
        print_status("No existing CDDA installation found", prefix="⚠")
        print()
        print("  Please download CDDA manually:")
        print(f"    1. Visit: {CDDA_RELEASES_URL}")
        print("    2. Download the latest macOS (Darwin) .dmg file")
        print("    3. Install to /Applications/Cataclysm.app")
        print("    4. Run this script again")
        print()
        print("  Or specify a custom CDDA location:")
        print("    export CDDA_PATH=/path/to/Cataclysm.app")
        print()
        sys.exit(1)


def setup_linux() -> None:
    """Setup CDDA on Linux by building from source."""
    print_status("Setting up CDDA for Linux (build from source)...")
    print_status("This may take 5-15 minutes depending on your CPU...", prefix="  ")

    # Clone repository
    print_status("Cloning CDDA repository...")
    try:
        subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", CDDA_VERSION, CDDA_LINUX_REPO, str(CDDA_DIR)],
            check=True
        )
        print_status("Repository cloned", prefix="  ✓")
    except subprocess.CalledProcessError:
        print_error("Failed to clone CDDA repository. Ensure git is installed.")

    # Build
    print_status("Building CDDA...")
    try:
        subprocess.run(
            ["make", "-C", str(CDDA_DIR), "TILES=1", "SOUND=1", "RELEASE=1"],
            check=True
        )
        print_status("Build complete", prefix="  ✓")
    except subprocess.CalledProcessError:
        print_error("Build failed. Ensure make, gcc, and required libraries are installed.")


def validate_installation() -> None:
    """Validate that CDDA is properly installed."""
    print_status("Validating CDDA installation...")

    system = platform.system()
    if system == "Darwin":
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

        if not executable:
            print_error(f"CDDA executable not found in any expected location")

        data_dir = CDDA_DIR / "Cataclysm.app" / "Contents" / "Resources" / "data"
    elif system == "Linux":
        executable = CDDA_DIR / "cataclysm-tiles"
        data_dir = CDDA_DIR / "data"
    else:
        print_error(f"Unsupported platform: {system}")
        return

    # Check executable exists
    print_status(f"Executable found: {executable}", prefix="  ✓")

    # Check executable permissions
    if not executable.is_file() or not executable.stat().st_mode & 0o111:
        print_error(f"CDDA executable is not executable: {executable}")
    print_status("Executable has correct permissions", prefix="  ✓")

    # Check data directory
    if not data_dir.exists():
        print_error(f"CDDA data directory not found at: {data_dir}")
    print_status(f"Data directory found: {data_dir}", prefix="  ✓")

    # Check for JSON data files
    json_dir = data_dir / "json"
    if not json_dir.exists() or not list(json_dir.glob("**/*.json")):
        print_error(f"CDDA JSON data files not found in: {json_dir}")
    print_status(f"JSON data files found in: {json_dir}", prefix="  ✓")

    print_status("✓ CDDA installation validated successfully!", prefix="")


def main() -> None:
    """Main setup script entry point."""
    parser = argparse.ArgumentParser(description="Setup CDDA for CDDAi project")
    parser.add_argument("--force", action="store_true", help="Force re-download/rebuild")
    args = parser.parse_args()

    print("=" * 60)
    print("CDDA Setup Script (Story 0.1)")
    print("=" * 60)
    print()

    # Check if already installed
    if check_cdda_installed() and not args.force:
        print_status("✓ CDDA is already installed!", prefix="")
        print_status(f"  Location: {CDDA_DIR}", prefix="")
        print_status("  Use --force to re-download/rebuild", prefix="")
        sys.exit(0)

    if args.force and CDDA_DIR.exists():
        print_status("Removing existing CDDA installation (--force)...")
        shutil.rmtree(CDDA_DIR)
        print_status("Removed", prefix="  ✓")

    # Platform detection
    system = platform.system()
    print_status(f"Detected platform: {system}")
    print()

    # Setup based on platform
    if system == "Darwin":  # macOS
        setup_macos()
    elif system == "Linux":
        setup_linux()
    else:
        print_error(f"Unsupported platform: {system}. Only macOS and Linux are supported.")

    print()

    # Validate installation
    validate_installation()

    print()
    print("=" * 60)
    print("✓ CDDA setup complete!")
    print("=" * 60)
    print()
    print(f"CDDA installed at: {CDDA_DIR}")
    print()
    print("Next steps:")
    print("  1. Run tests: pytest")
    print("  2. Run validation: python scripts/validate_cdda.py")
    print()


if __name__ == "__main__":
    main()
