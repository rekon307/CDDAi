"""Logging configuration for CDDA AI system."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Optional


def configure_logging(
    log_file: Path | str | None = None,
    level: int = logging.DEBUG,
    console_level: int = logging.INFO,
) -> logging.Logger:
    """
    Configure logging for the CDDA AI system (AC#9, AC#10).

    Args:
        log_file: Path to log file (None for console-only)
        level: File logging level (default: DEBUG for comprehensive logging)
        console_level: Console logging level (default: INFO)

    Returns:
        Root logger instance
    """
    # Define log format with timestamp, logger name, level, and message
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)  # Capture all levels, filter at handler level

    # Clear existing handlers
    root_logger.handlers.clear()

    # Console handler (INFO and above)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_formatter = logging.Formatter(log_format, datefmt=date_format)
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file is not None:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(log_format, datefmt=date_format)
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)

    return root_logger


def create_session_log_path(logs_dir: Path | str, session_id: str | None = None) -> Path:
    """
    Create a timestamped log file path for a session (AC#10).

    Args:
        logs_dir: Directory to store logs
        session_id: Optional session identifier (default: timestamp-based)

    Returns:
        Path to session log file
    """
    from datetime import datetime

    logs_path = Path(logs_dir)
    logs_path.mkdir(parents=True, exist_ok=True)

    if session_id is None:
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    return logs_path / f"session_{session_id}.log"


def write_session_header(log_file: Path, metadata: dict[str, str]) -> None:
    """
    Write session metadata header to log file (AC#10).

    Args:
        log_file: Path to log file
        metadata: Session metadata dictionary
    """
    with open(log_file, "a", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("CDDA AI Session Log\n")
        f.write("=" * 80 + "\n")
        for key, value in metadata.items():
            f.write(f"{key}: {value}\n")
        f.write("=" * 80 + "\n\n")


def rotate_old_logs(logs_dir: Path | str, keep_count: int = 10) -> None:
    """
    Simple log rotation: keep only the most recent N session logs (AC#10).

    Args:
        logs_dir: Directory containing log files
        keep_count: Number of recent logs to keep
    """
    logs_path = Path(logs_dir)
    if not logs_path.exists():
        return

    # Find all session log files
    log_files = sorted(logs_path.glob("session_*.log"), key=lambda p: p.stat().st_mtime, reverse=True)

    # Delete old logs beyond keep_count
    for old_log in log_files[keep_count:]:
        try:
            old_log.unlink()
        except Exception:
            pass  # Best effort cleanup
