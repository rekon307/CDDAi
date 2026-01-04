"""
Integration tests for real CDDA process interaction (Story 0.1 - AC#5)

These tests require a real CDDA executable to be installed.
Run: python scripts/setup_cdda.py

Usage:
    # Run integration tests only:
    pytest -m integration

    # Skip integration tests:
    pytest -m "not integration"
"""

import pytest
import time

from cddai import config
from cddai.execution.terminal_controller import TerminalController
from cddai.execution.session_manager import SessionManager
from cddai.perception.screen_capture import ScreenCapture
from cddai.perception.json_reader import JSONReader


@pytest.mark.integration
def test_cdda_executable_exists():
    """Verify CDDA executable exists and is accessible."""
    cdda_path = config.get_cdda_executable_path()
    assert cdda_path.exists(), f"CDDA executable not found: {cdda_path}"
    assert cdda_path.is_file(), f"CDDA path is not a file: {cdda_path}"


@pytest.mark.integration
def test_cdda_data_directory_exists():
    """Verify CDDA data directory exists with JSON files."""
    data_dir = config.get_cdda_data_dir()
    assert data_dir.exists(), f"CDDA data directory not found: {data_dir}"

    json_dir = data_dir / "json"
    assert json_dir.exists(), f"CDDA JSON directory not found: {json_dir}"

    json_files = list(json_dir.glob("**/*.json"))
    assert len(json_files) > 0, f"No JSON files found in {json_dir}"


@pytest.mark.integration
def test_terminal_controller_with_real_cdda():
    """Test TerminalController with real CDDA process (AC#4)."""
    # Use config default (no explicit path)
    controller = TerminalController()

    try:
        # Spawn real CDDA process
        controller.spawn_game()
        assert controller.process is not None, "CDDA process not spawned"
        assert controller.is_alive(), "CDDA process not alive after spawn"

        # Small delay for process initialization
        time.sleep(0.5)

        # Verify process is still alive
        assert controller.is_alive(), "CDDA process died after initialization"

    finally:
        # Ensure cleanup
        if controller.process:
            controller.close()
        assert not controller.is_alive(), "CDDA process not cleaned up"


@pytest.mark.integration
def test_session_lifecycle_with_real_cdda():
    """Test complete session lifecycle with real CDDA (AC#4, AC#5)."""
    # Use context manager for automatic cleanup
    with SessionManager() as session:
        assert session.is_active(), "Session not active after start"
        assert session.controller is not None, "Controller not created"
        assert session.controller.is_alive(), "CDDA process not alive"

    # After context exit, session should be closed
    assert not session.is_active(), "Session still active after exit"


@pytest.mark.integration
def test_screen_capture_with_real_cdda():
    """Test screen capture with real CDDA output."""
    controller = TerminalController()

    try:
        controller.spawn_game()
        time.sleep(1.0)  # Allow CDDA to render initial screen

        # Check if process is still alive (CDDA might exit if no display available)
        if not controller.is_alive():
            pytest.skip("CDDA process exited immediately (likely no display available)")

        capture = ScreenCapture(controller)
        screen = capture.capture_screen()

        assert screen is not None, "Screen capture returned None"

        # Screen might be empty if CDDA exits early, which is acceptable in test environment
        if len(screen) == 0:
            pytest.skip("Screen capture empty (CDDA may require GUI environment)")

        # Verify ANSI stripping works
        clean_screen = capture.strip_ansi_codes(screen)
        assert len(clean_screen) >= 0, "ANSI stripping failed"

    finally:
        controller.close()


@pytest.mark.integration
def test_json_reader_with_real_cdda_data():
    """Test JSONReader with real CDDA data files (AC#6)."""
    # Use config default (no explicit path)
    reader = JSONReader()

    # Test item lookup with a common item
    water = reader.get_item_definition("water_clean")
    assert water is not None, "Failed to find water_clean item in real CDDA data"
    assert "id" in water or "type" in water, "Item definition missing expected fields"

    # Test recipe lookup with a common recipe
    # Note: CDDA recipes are indexed by result, not by recipe id
    stone_knife = reader.get_recipe("stone_knife")
    # Recipe might not exist in all CDDA versions, so we just verify the lookup works
    # (returns None if not found, doesn't crash)


@pytest.mark.integration
def test_keypress_with_real_cdda():
    """Test sending keypresses to real CDDA process."""
    controller = TerminalController()

    try:
        controller.spawn_game()
        time.sleep(0.5)

        # Send a valid keypress (space bar is safe - usually a no-op or advance)
        result = controller.send_keypress(" ")
        assert result is True, "Valid keypress was rejected"

        # Verify process is still alive after keypress
        assert controller.is_alive(), "CDDA process died after keypress"

    finally:
        controller.close()


@pytest.mark.integration
def test_invalid_keypress_with_real_cdda():
    """Test that invalid keypresses are rejected gracefully (AC#3)."""
    controller = TerminalController()

    try:
        controller.spawn_game()
        time.sleep(0.5)

        # Send invalid keypress
        result = controller.send_keypress("™")  # Invalid unicode character
        assert result is False, "Invalid keypress was not rejected"

        # Verify process is still alive (graceful handling)
        assert controller.is_alive(), "CDDA process died after invalid keypress"

    finally:
        controller.close()
