"""Unit tests for logging configuration."""

import logging
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cddai.logging_config import (  # noqa: E402
    configure_logging,
    create_session_log_path,
    rotate_old_logs,
    write_session_header,
)


def test_configure_logging_console_only() -> None:
    """Test console-only logging configuration."""
    logger = configure_logging(log_file=None)
    assert logger is not None
    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.StreamHandler)


def test_configure_logging_with_file(tmp_path: Path) -> None:
    """Test logging configuration with file output."""
    log_file = tmp_path / "test.log"
    logger = configure_logging(log_file=log_file)

    assert logger is not None
    assert len(logger.handlers) == 2  # Console + File
    assert log_file.exists()


def test_configure_logging_creates_parent_dirs(tmp_path: Path) -> None:
    """Test that logging creates parent directories if needed."""
    log_file = tmp_path / "logs" / "subdir" / "test.log"
    configure_logging(log_file=log_file)

    assert log_file.exists()
    assert log_file.parent.exists()


def test_create_session_log_path_default_session_id(tmp_path: Path) -> None:
    """Test creating session log path with auto-generated session ID."""
    log_path = create_session_log_path(tmp_path)

    assert log_path.parent == tmp_path
    assert log_path.name.startswith("session_")
    assert log_path.name.endswith(".log")


def test_create_session_log_path_custom_session_id(tmp_path: Path) -> None:
    """Test creating session log path with custom session ID."""
    log_path = create_session_log_path(tmp_path, session_id="test123")

    assert log_path == tmp_path / "session_test123.log"


def test_create_session_log_path_creates_directory(tmp_path: Path) -> None:
    """Test that create_session_log_path creates logs directory."""
    logs_dir = tmp_path / "logs"
    log_path = create_session_log_path(logs_dir)

    assert logs_dir.exists()
    assert log_path.parent == logs_dir


def test_write_session_header(tmp_path: Path) -> None:
    """Test writing session metadata header to log file."""
    log_file = tmp_path / "test.log"
    log_file.touch()

    metadata = {
        "start_time": "2025-01-01 12:00:00",
        "python_version": "3.11.0",
        "cdda_path": "/path/to/cdda",
    }

    write_session_header(log_file, metadata)

    content = log_file.read_text()
    assert "CDDA AI Session Log" in content
    assert "start_time: 2025-01-01 12:00:00" in content
    assert "python_version: 3.11.0" in content
    assert "cdda_path: /path/to/cdda" in content


def test_rotate_old_logs_no_logs(tmp_path: Path) -> None:
    """Test log rotation with no existing logs."""
    rotate_old_logs(tmp_path, keep_count=5)
    # Should not crash


def test_rotate_old_logs_keeps_recent(tmp_path: Path) -> None:
    """Test that log rotation keeps most recent logs."""
    # Create 10 log files with different timestamps
    import time

    log_files = []
    for i in range(10):
        log_file = tmp_path / f"session_{i:02d}.log"
        log_file.write_text(f"log {i}")
        log_files.append(log_file)
        time.sleep(0.01)  # Ensure different modification times

    # Keep only 5 most recent
    rotate_old_logs(tmp_path, keep_count=5)

    remaining_logs = sorted(tmp_path.glob("session_*.log"))
    assert len(remaining_logs) == 5

    # Verify the most recent 5 are kept (05-09)
    for log_file in log_files[-5:]:
        assert log_file.exists()

    # Verify the oldest 5 are deleted (00-04)
    for log_file in log_files[:5]:
        assert not log_file.exists()


def test_rotate_old_logs_nonexistent_directory(tmp_path: Path) -> None:
    """Test log rotation with nonexistent directory."""
    nonexistent = tmp_path / "does_not_exist"
    rotate_old_logs(nonexistent, keep_count=5)
    # Should not crash


def test_logging_format_includes_timestamp(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Test that log format includes timestamp."""
    log_file = tmp_path / "test.log"
    configure_logging(log_file=log_file)

    test_logger = logging.getLogger("test")
    with caplog.at_level(logging.INFO):
        test_logger.info("Test message")

    # Check log file content
    content = log_file.read_text()
    # Format: YYYY-MM-DD HH:MM:SS - logger_name - LEVEL - message
    assert " - test - INFO - Test message" in content
    # Should have timestamp at start (pattern: YYYY-MM-DD)
    lines = content.strip().split("\n")
    if lines:
        assert "-" in lines[0][:20]  # Timestamp should be in first 20 chars
