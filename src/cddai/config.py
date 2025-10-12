"""
CDDAi Configuration Module (Story 0.1 - AC#3, AC#9)

Provides default paths and configuration values for the CDDAi project.
Supports environment variable overrides for advanced users.
"""

import os
import platform
from pathlib import Path

# Project root detection
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# CDDA Configuration
def get_cdda_executable_path() -> Path:
    """
    Get CDDA executable path with environment variable override support.

    Priority:
    1. CDDA_PATH environment variable (if set)
    2. Project-local CDDA installation (default)

    Returns:
        Path to CDDA executable

    Raises:
        FileNotFoundError: If CDDA executable not found at resolved path

    Environment Variables:
        CDDA_PATH: Override default CDDA location (advanced users)

    Example:
        # Use default (project-local)
        >>> path = get_cdda_executable_path()

        # Use custom location
        >>> os.environ["CDDA_PATH"] = "/custom/path/to/Cataclysm.app"
        >>> path = get_cdda_executable_path()
    """
    # Check for environment variable override
    env_path = os.getenv("CDDA_PATH")
    if env_path:
        custom_path = Path(env_path)
        if custom_path.exists():
            return custom_path
        raise FileNotFoundError(f"CDDA_PATH environment variable points to non-existent path: {env_path}")

    # Default: project-local CDDA installation
    system = platform.system()
    if system == "Darwin":  # macOS
        # Try multiple possible executable locations
        base_app = PROJECT_ROOT / "cdda" / "Cataclysm.app"
        possible_executables = [
            base_app / "Contents" / "Resources" / "cataclysm",  # Modern macOS builds
            base_app / "Contents" / "MacOS" / "cataclysm-tiles",  # Older builds
            base_app / "Contents" / "MacOS" / "cataclysm",  # Alternative location
        ]
        for exe in possible_executables:
            if exe.exists():
                return exe
        raise FileNotFoundError(
            f"CDDA executable not found in project at {base_app}. Run: python scripts/setup_cdda.py"
        )
    elif system == "Linux":
        cdda_exe = PROJECT_ROOT / "cdda" / "cataclysm-tiles"
        if cdda_exe.exists():
            return cdda_exe
        raise FileNotFoundError(
            f"CDDA executable not found at {cdda_exe}. Run: python scripts/setup_cdda.py"
        )
    else:
        raise NotImplementedError(f"Unsupported platform: {system}")


def get_cdda_data_dir() -> Path:
    """
    Get CDDA data directory path.

    Returns:
        Path to CDDA data directory containing JSON files

    Raises:
        FileNotFoundError: If data directory not found

    Example:
        >>> data_dir = get_cdda_data_dir()
        >>> items_dir = data_dir / "json" / "items"
    """
    # Check for environment variable override
    env_path = os.getenv("CDDA_PATH")
    if env_path:
        custom_path = Path(env_path)
        # Detect if it's an app bundle or direct path
        if custom_path.name.endswith(".app"):
            data_dir = custom_path / "Contents" / "Resources" / "data"
        else:
            data_dir = custom_path.parent / "data"
        if data_dir.exists():
            return data_dir
        raise FileNotFoundError(f"CDDA data directory not found at: {data_dir}")

    # Default: project-local CDDA installation
    system = platform.system()
    if system == "Darwin":  # macOS
        data_dir = PROJECT_ROOT / "cdda" / "Cataclysm.app" / "Contents" / "Resources" / "data"
        if data_dir.exists():
            return data_dir
        raise FileNotFoundError(
            f"CDDA data directory not found at {data_dir}. Run: python scripts/setup_cdda.py"
        )
    elif system == "Linux":
        data_dir = PROJECT_ROOT / "cdda" / "data"
        if data_dir.exists():
            return data_dir
        raise FileNotFoundError(
            f"CDDA data directory not found at {data_dir}. Run: python scripts/setup_cdda.py"
        )
    else:
        raise NotImplementedError(f"Unsupported platform: {system}")


# Default values
DEFAULT_CDDA_PATH = PROJECT_ROOT / "cdda"  # Base CDDA directory

# Export public API
__all__ = [
    "get_cdda_executable_path",
    "get_cdda_data_dir",
    "DEFAULT_CDDA_PATH",
    "PROJECT_ROOT",
]
