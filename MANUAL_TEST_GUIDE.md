# Manual Testing Guide for CDDAi Epic 1

This guide walks you through manually testing the core infrastructure we've built in Epic 1.

## Prerequisites

### 1. Python Version
You need Python 3.10 or higher:
```bash
python3 --version
# Should show 3.10.x, 3.11.x, 3.12.x, or 3.13.x
```

### 2. Install the Package
From the project root, install in editable mode:
```bash
# Install the package and dependencies
pip install -e .

# Or install with dev dependencies for testing
pip install -e ".[dev]"
```

This will install:
- pexpect 4.9.0 (terminal automation)
- pytest, mypy, black (if using [dev])

### 3. Verify Installation
```bash
python3 -c "import cddai; print('CDDAi package imported successfully')"
python3 -c "import pexpect; print(f'pexpect {pexpect.__version__} installed')"
```

## Quick Start - Run the Demo

### Option 1: Mock Mode (No CDDA Required) - Recommended First
This tests the infrastructure without needing CDDA installed:

```bash
python3 demo_manual_test.py
# Choose option 1 when prompted
```

**What it tests:**
- ✓ SessionManager lifecycle management
- ✓ TerminalController error handling
- ✓ Keypress validation logic
- ✓ Health monitoring setup
- ✓ Logging system with file output

**Expected output:**
- All tests should PASS
- Log file created at `logs/demo.log`
- No errors or exceptions

### Option 2: CDDA Mode (Requires CDDA Installation)
If you have CDDA installed, test with the real game:

```bash
python3 demo_manual_test.py
# Choose option 2 when prompted
# Enter your CDDA path when asked (e.g., /Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles)
```

**What it tests:**
- ✓ Real process spawning
- ✓ Session startup and validation
- ✓ Health checking on live process
- ✓ Graceful shutdown with cleanup
- ✓ Context manager pattern

**Expected behavior:**
- CDDA window should open briefly
- Session runs for 3 seconds
- CDDA closes gracefully
- No zombie processes left behind

## Running the Test Suite

### Run All Tests
```bash
# Run full test suite (80 tests)
python -m pytest tests/ -v

# Should show:
# 80 passed
```

### Run with Coverage
```bash
python tools/run_coverage.py

# Should show >80% coverage for all components
```

### Run Specific Component Tests
```bash
# Terminal Controller tests
python -m pytest tests/unit/test_terminal_controller.py -v

# Session Manager tests
python -m pytest tests/unit/test_session_manager.py -v

# Logging tests
python -m pytest tests/unit/test_logging_config.py -v
```

## What You've Built (Epic 1 Components)

### 1. TerminalController (`src/cddai/execution/terminal_controller.py`)
- Spawns and controls CDDA process using pexpect
- Validates keypresses (security whitelist)
- Monitors process health (crash detection, timeout detection)
- Graceful shutdown with force-kill fallback
- **Test it**: Check logs show ERROR on crashes, WARNING on timeouts

### 2. SessionManager (`src/cddai/execution/session_manager.py`)
- Complete session lifecycle management
- Validates CDDA executable before starting
- Context manager pattern for automatic cleanup
- Tracks session metadata (start time, Python version)
- **Test it**: Use `with SessionManager(...) as session:` pattern

### 3. Logging System (`src/cddai/logging_config.py`)
- File-based logging with timestamp-based names
- Session metadata headers in log files
- Log rotation (keeps 10 most recent)
- Multiple levels: DEBUG (file), INFO (console)
- **Test it**: Check `logs/session_*.log` files

### 4. ScreenCapture (`src/cddai/perception/screen_capture.py`)
- Captures ASCII terminal output
- ANSI code stripping
- Timeout detection for hanging captures
- **Test it**: Unit tests in `tests/unit/test_screen_capture.py`

### 5. JSONReader (`src/cddai/perception/json_reader.py`)
- Reads CDDA save files and data files
- Caching for static data (items, recipes)
- Graceful error handling for missing/corrupt files
- **Test it**: Unit tests in `tests/unit/test_json_reader.py`

### 6. StateComposer (`src/cddai/perception/state_composer.py`)
- Merges ASCII + JSON into unified GameState
- Consistency scoring (validates data agreement)
- Conflict resolution (prefers ASCII for immediacy)
- **Test it**: Unit tests in `tests/unit/test_state_composer.py`

### 7. GameState Model (`src/cddai/models/game_state.py`)
- Unified data model for game state
- Type-safe with modern Python type hints
- Includes validation metrics (consistency_score)
- **Test it**: Check it imports: `python -c "from cddai.models import GameState; print(GameState)"`

## Troubleshooting

### Import Errors
```bash
# If you get "ModuleNotFoundError: No module named 'cddai'"
pip install -e .
```

### Permission Errors
```bash
# If CDDA path is not executable
chmod +x /path/to/cataclysm-tiles
```

### pexpect Not Found
```bash
# Install pexpect
pip install pexpect==4.9.0
```

### Tests Failing
```bash
# Check Python version (need 3.10+)
python3 --version

# Reinstall dependencies
pip install -e ".[dev]"

# Run specific failing test with verbose output
python -m pytest tests/unit/test_whatever.py -v -s
```

## Verifying Epic 1 Completion

Run this checklist:

- [ ] `pip install -e .` succeeds
- [ ] `python3 demo_manual_test.py` runs without errors (mock mode)
- [ ] Log file created at `logs/demo.log`
- [ ] `python -m pytest tests/ -v` shows "80 passed"
- [ ] `python tools/run_coverage.py` shows >80% coverage
- [ ] All 5 stories marked "Done" or "Ready for Review"
- [ ] No zombie processes after running tests

If all checks pass: **Epic 1 is complete and ready for Epic 2!**

## Next Steps After Manual Testing

1. **Review logs**: Check `logs/demo.log` to see logging in action
2. **Code review**: Review generated review notes in `docs/stories/story-1.5.md`
3. **Backlog items**: See `docs/backlog.md` for 6 non-blocking enhancements
4. **Epic 2**: Begin AI Decision Layer implementation

## Questions?

- Review story files: `docs/stories/story-1.*.md`
- Check tech spec: `docs/tech-spec-epic-1.md`
- See test examples: `tests/unit/test_*.py`

---

**Epic 1 Status**: ✅ COMPLETE (Stories 1.1-1.5 implemented, tested, reviewed)
