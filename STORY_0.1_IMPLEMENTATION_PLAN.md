# Story 0.1 Implementation Plan: CDDA Distribution Management

**Status:** Ready for Implementation
**Priority:** CRITICAL - Foundational Infrastructure
**Estimated Time:** 2-4 hours
**Created:** 2025-10-12

---

## Executive Summary

Story 0.1 addresses the fundamental architectural gap where CDDAi currently assumes external CDDA installation. This story integrates CDDA into the project repository, enabling:

✅ **Real testing** with actual CDDA (no mocks)
✅ **One-command setup** for new developers
✅ **Version consistency** across all environments
✅ **Reproducible builds** for AI agent development

---

## Quick Start Implementation

### Phase 1: CDDA Integration (30 minutes)

```bash
# 1. Navigate to project root
cd "/Users/rek/MAIN/1. Projects/CDDAi"

# 2. Add CDDA as git submodule
git submodule add https://github.com/CleverRaven/Cataclysm-DDA.git cdda

# 3. Initialize and fetch submodule
git submodule update --init --recursive

# 4. Pin to stable version (check latest stable tag first)
cd cdda
git checkout 0.G  # or latest stable release tag
cd ..

# 5. Commit submodule
git add .gitmodules cdda
git commit -m "Add CDDA as git submodule (Story 0.1)"
```

### Phase 2: Automated Setup Script (45 minutes)

Create `scripts/setup_cdda.py`:

```python
#!/usr/bin/env python3
"""
Automated CDDA setup for CDDAi project.
Downloads or builds CDDA based on platform detection.
"""

import platform
import subprocess
import sys
import urllib.request
from pathlib import Path


def detect_platform():
    """Detect operating system."""
    system = platform.system()
    if system == "Darwin":
        return "macos"
    elif system == "Linux":
        return "linux"
    else:
        raise RuntimeError(f"Unsupported platform: {system}")


def download_macos_binary(cdda_dir: Path, version: str = "0.G"):
    """Download pre-built macOS binary."""
    print(f"Downloading CDDA {version} for macOS...")

    # Check if binary already exists
    binary_path = cdda_dir / "cataclysm-tiles"
    if binary_path.exists():
        print(f"✓ CDDA binary already exists at {binary_path}")
        return True

    # Note: CDDA doesn't provide direct binary downloads, must build from source
    print("macOS requires building from source (no official pre-built binaries)")
    return build_from_source(cdda_dir)


def build_from_source(cdda_dir: Path):
    """Build CDDA from source."""
    print("Building CDDA from source...")
    print("This may take 5-15 minutes depending on your system...")

    if not cdda_dir.exists():
        print(f"✗ Error: CDDA directory not found at {cdda_dir}")
        print("Run: git submodule update --init --recursive")
        return False

    try:
        # Run CDDA's build system
        result = subprocess.run(
            ["make", "TILES=1", "SOUND=1", "RELEASE=1"],
            cwd=cdda_dir,
            check=True,
            capture_output=True,
            text=True
        )

        # Verify binary was created
        binary_path = cdda_dir / "cataclysm-tiles"
        if binary_path.exists():
            print(f"✓ CDDA built successfully: {binary_path}")
            return True
        else:
            print("✗ Build completed but binary not found")
            return False

    except subprocess.CalledProcessError as e:
        print(f"✗ Build failed: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        return False
    except FileNotFoundError:
        print("✗ Error: 'make' command not found")
        print("Install Xcode Command Line Tools: xcode-select --install")
        return False


def validate_installation(cdda_dir: Path):
    """Validate CDDA installation."""
    print("\nValidating CDDA installation...")

    checks = []

    # Check 1: CDDA directory exists
    if cdda_dir.exists():
        print("✓ CDDA directory exists")
        checks.append(True)
    else:
        print(f"✗ CDDA directory not found: {cdda_dir}")
        checks.append(False)

    # Check 2: Executable exists
    binary_path = cdda_dir / "cataclysm-tiles"
    if binary_path.exists():
        print(f"✓ CDDA executable exists: {binary_path}")
        checks.append(True)
    else:
        print(f"✗ CDDA executable not found: {binary_path}")
        checks.append(False)

    # Check 3: Executable has execute permissions
    if binary_path.exists() and binary_path.stat().st_mode & 0o111:
        print("✓ CDDA executable has execute permissions")
        checks.append(True)
    else:
        print("✗ CDDA executable lacks execute permissions")
        if binary_path.exists():
            print(f"  Fix with: chmod +x {binary_path}")
        checks.append(False)

    # Check 4: Data directory exists
    data_dir = cdda_dir / "data"
    if data_dir.exists():
        print(f"✓ CDDA data directory exists: {data_dir}")
        checks.append(True)
    else:
        print(f"✗ CDDA data directory not found: {data_dir}")
        checks.append(False)

    # Check 5: JSON data files exist
    items_dir = data_dir / "json" / "items"
    if items_dir.exists() and list(items_dir.glob("*.json")):
        print(f"✓ CDDA JSON data files found")
        checks.append(True)
    else:
        print(f"✗ CDDA JSON data files not found in {items_dir}")
        checks.append(False)

    return all(checks)


def main():
    """Main setup workflow."""
    print("=" * 80)
    print("CDDAi - CDDA Setup Script")
    print("=" * 80)
    print()

    # Determine project root
    project_root = Path(__file__).parent.parent
    cdda_dir = project_root / "cdda"

    print(f"Project root: {project_root}")
    print(f"CDDA directory: {cdda_dir}")
    print()

    # Detect platform
    try:
        platform_name = detect_platform()
        print(f"Platform detected: {platform_name}")
        print()
    except RuntimeError as e:
        print(f"✗ {e}")
        sys.exit(1)

    # Check if submodule is initialized
    if not cdda_dir.exists() or not list(cdda_dir.iterdir()):
        print("CDDA submodule not initialized.")
        print("Initializing submodule...")
        try:
            subprocess.run(
                ["git", "submodule", "update", "--init", "--recursive"],
                cwd=project_root,
                check=True
            )
            print("✓ Submodule initialized")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to initialize submodule: {e}")
            sys.exit(1)

    # Build/download based on platform
    if platform_name == "macos":
        success = download_macos_binary(cdda_dir)
    elif platform_name == "linux":
        success = build_from_source(cdda_dir)
    else:
        print(f"✗ Unsupported platform: {platform_name}")
        sys.exit(1)

    if not success:
        print("\n✗ CDDA setup failed")
        sys.exit(1)

    # Validate installation
    if validate_installation(cdda_dir):
        print("\n" + "=" * 80)
        print("✓ CDDA setup complete!")
        print("=" * 80)
        print()
        print(f"CDDA executable: {cdda_dir / 'cataclysm-tiles'}")
        print(f"CDDA data: {cdda_dir / 'data'}")
        print()
        print("Next steps:")
        print("  1. Run tests: python -m pytest tests/ -v")
        print("  2. Run demo: python demo_manual_test.py")
        sys.exit(0)
    else:
        print("\n✗ CDDA validation failed")
        print("Please check error messages above and retry")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

### Phase 3: Update Configuration (20 minutes)

Create `src/cddai/config.py`:

```python
"""CDDAi configuration with sane defaults."""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent.parent

# CDDA executable path (can be overridden via environment variable)
CDDA_PATH = Path(os.getenv(
    "CDDA_PATH",
    str(PROJECT_ROOT / "cdda" / "cataclysm-tiles")
))

# CDDA data directory (for JSON files)
CDDA_DATA_PATH = Path(os.getenv(
    "CDDA_DATA_PATH",
    str(PROJECT_ROOT / "cdda" / "data")
))

# Logs directory
LOGS_DIR = PROJECT_ROOT / "logs"
```

Update `src/cddai/execution/terminal_controller.py`:

```python
# Add at top of file
from cddai.config import CDDA_PATH

# Update __init__ signature to use default
def __init__(self, cdda_path: Path | str = CDDA_PATH) -> None:
    # ... rest of implementation
```

### Phase 4: Update .gitignore (5 minutes)

Add to `.gitignore`:

```gitignore
# CDDA build artifacts
cdda/build/
cdda/*.o
cdda/cataclysm-tiles
cdda/cataclysm
cdda/.deps/
cdda/obj/
```

### Phase 5: Update README (15 minutes)

Update README.md Quick Start section:

```markdown
## Quick Start

### 1. Clone Repository
git clone <your-repo-url>
cd CDDAi
git submodule update --init --recursive

### 2. Setup CDDA (One Command)
python3 scripts/setup_cdda.py

This will:
- Initialize CDDA git submodule
- Build CDDA from source (~10 minutes)
- Validate installation

### 3. Install Python Dependencies
pip install -e ".[dev]"

### 4. Run Tests
python -m pytest tests/ -v

### 5. Run Demo
python3 demo_manual_test.py
```

Add attribution section:

```markdown
## Third-Party Software

This project bundles [Cataclysm: Dark Days Ahead](https://cataclysmdda.org/)
under the Creative Commons Attribution ShareAlike 3.0 license (CC BY-SA 3.0).

See THIRD_PARTY_LICENSES.md for complete license text.
```

---

## Testing Strategy

### Integration Test Example

Create `tests/integration/test_cdda_integration.py`:

```python
"""Integration tests with real CDDA."""

import pytest
import time
from pathlib import Path

from cddai.config import CDDA_PATH
from cddai.execution.terminal_controller import TerminalController
from cddai.execution.session_manager import SessionManager


@pytest.mark.integration
def test_cdda_spawns_successfully():
    """Test that CDDA executable spawns and responds."""
    if not CDDA_PATH.exists():
        pytest.skip("CDDA not installed, run: python scripts/setup_cdda.py")

    controller = TerminalController(CDDA_PATH)
    controller.spawn_game()

    try:
        assert controller.is_alive(), "CDDA process should be alive"
        time.sleep(1)  # Let it initialize
        assert controller.is_alive(), "CDDA should remain alive after 1 second"
    finally:
        controller.close()


@pytest.mark.integration
def test_session_manager_with_real_cdda():
    """Test SessionManager with real CDDA process."""
    if not CDDA_PATH.exists():
        pytest.skip("CDDA not installed")

    with SessionManager(
        cdda_path=CDDA_PATH,
        verify_initial_state=True,
        enable_file_logging=False
    ) as session:
        assert session.is_active()
        time.sleep(2)

        # Test health check
        if session.controller:
            is_healthy, msg = session.controller.check_health()
            assert is_healthy, f"CDDA should be healthy: {msg}"

    # Session should close cleanly
```

Run with:
```bash
pytest tests/integration/ -v -m integration
```

---

## Estimated Timeline

| Phase | Task | Time | Dependencies |
|-------|------|------|--------------|
| 1 | Add git submodule | 10 min | git |
| 2 | Create setup script | 45 min | Python |
| 3 | Build CDDA | 10-15 min | make, C++ compiler |
| 4 | Update config.py | 20 min | - |
| 5 | Update .gitignore | 5 min | - |
| 6 | Update README | 15 min | - |
| 7 | Create integration tests | 30 min | pytest |
| 8 | Validate & test | 30 min | - |

**Total:** 2-4 hours (including CDDA build time)

---

## Prerequisites

### macOS
```bash
# Install Xcode Command Line Tools (for make, clang)
xcode-select --install

# Verify
make --version
clang --version
```

### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install build-essential libncurses5-dev libsdl2-dev \
    libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev
```

---

## Verification Checklist

After implementation, verify:

- [ ] `git submodule status` shows CDDA initialized
- [ ] `cdda/cataclysm-tiles` exists and is executable
- [ ] `python scripts/setup_cdda.py` completes successfully
- [ ] `python -c "from cddai.config import CDDA_PATH; print(CDDA_PATH)"` shows project-local path
- [ ] `pytest tests/integration/ -v -m integration` passes
- [ ] `python demo_manual_test.py` works without external CDDA
- [ ] Fresh clone + `python scripts/setup_cdda.py` works on clean system

---

## Migration Notes for Epic 1

**Existing Epic 1 stories (1.1-1.5) remain unchanged** - they continue to work with mocked tests.

**After Story 0.1:**
- All new development uses real CDDA
- Integration tests supplement (not replace) unit tests
- Default path changes from external to project-local
- Demo script works immediately after clone + setup

**Backward Compatibility:**
- Environment variable `CDDA_PATH` overrides default
- Existing tests continue to pass (mocks still valid)
- No breaking changes to existing API

---

## Success Criteria

Story 0.1 is complete when:

1. ✅ New developer can run `python scripts/setup_cdda.py` and have working CDDA
2. ✅ All tests pass with project-local CDDA (no external installation needed)
3. ✅ Demo script works immediately after setup
4. ✅ CDDA version is pinned and consistent across environments
5. ✅ Attribution and licensing documented properly

---

**Ready to implement?** Start with Phase 1 (git submodule) and work through sequentially.

See `docs/stories/story-0.1.md` for complete story specification.
