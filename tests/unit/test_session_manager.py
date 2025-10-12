"""Unit tests for SessionManager."""

import sys
import types
from pathlib import Path
from typing import Optional
from unittest.mock import MagicMock

import pytest

# Mock pexpect before importing SessionManager
if "pexpect" not in sys.modules:
    pexpect_stub = types.ModuleType("pexpect")
    pexpect_stub.spawn = lambda *args, **kwargs: MagicMock()
    sys.modules["pexpect"] = pexpect_stub

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cddai.execution.session_manager import SessionManager  # noqa: E402
from cddai.execution.terminal_controller import TerminalController  # noqa: E402


@pytest.fixture()
def fake_executable(tmp_path: Path) -> Path:
    """Create a fake executable file."""
    path = tmp_path / "cataclysm"
    path.write_text("#!/bin/bash\nexit 0\n")
    path.chmod(0o755)
    return path


@pytest.fixture()
def mock_controller(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    """Create a mock TerminalController."""

    def create_mock_controller(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.is_alive.return_value = True
        mock.spawn_game.return_value = None
        mock.close.return_value = None
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        create_mock_controller,
    )
    return MagicMock()


def test_init(fake_executable: Path) -> None:
    """Test SessionManager initialization."""
    manager = SessionManager(fake_executable, enable_file_logging=False)
    assert manager.cdda_path == fake_executable
    assert manager.verify_initial_state is True
    assert manager.controller is None
    assert manager.session_start_time is None
    assert manager.enable_file_logging is False


def test_init_with_verify_disabled(fake_executable: Path) -> None:
    """Test SessionManager initialization with verify disabled."""
    manager = SessionManager(fake_executable, verify_initial_state=False, enable_file_logging=False)
    assert manager.verify_initial_state is False


def test_start_session_missing_executable(tmp_path: Path) -> None:
    """Test start_session fails with missing executable."""
    missing = tmp_path / "missing"
    manager = SessionManager(missing, enable_file_logging=False)
    assert manager.start_session() is False
    assert manager.controller is None


def test_start_session_non_executable(tmp_path: Path) -> None:
    """Test start_session fails with non-executable file."""
    path = tmp_path / "not_executable"
    path.write_text("not executable")
    path.chmod(0o644)
    manager = SessionManager(path, enable_file_logging=False)
    assert manager.start_session() is False


def test_start_session_success(fake_executable: Path, mock_controller: MagicMock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test successful session start."""
    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    manager = SessionManager(fake_executable, enable_file_logging=False)
    result = manager.start_session()

    assert result is True
    assert manager.controller is not None
    assert manager.session_start_time is not None
    assert "start_time" in manager.session_metadata
    assert "python_version" in manager.session_metadata


def test_start_session_spawn_failure(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test start_session handles spawn failure."""

    def failing_controller(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.side_effect = RuntimeError("Spawn failed")
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        failing_controller,
    )

    manager = SessionManager(fake_executable, enable_file_logging=False)
    assert manager.start_session() is False
    assert manager.controller is None


def test_start_session_verify_failure(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test start_session fails when initial verification fails."""
    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    def controller_dies_quickly(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        mock.is_alive.return_value = False  # Dies immediately
        mock.close.return_value = None
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_dies_quickly,
    )

    manager = SessionManager(fake_executable, verify_initial_state=True, enable_file_logging=False)
    assert manager.start_session() is False


def test_start_session_no_verify(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test start_session succeeds without verification."""

    def controller_with_dead_process(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        mock.is_alive.return_value = False  # Process dead
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_with_dead_process,
    )

    manager = SessionManager(fake_executable, verify_initial_state=False, enable_file_logging=False)
    result = manager.start_session()
    assert result is True  # Succeeds because verification is disabled


def test_end_session_no_active_session(fake_executable: Path) -> None:
    """Test end_session handles no active session."""
    manager = SessionManager(fake_executable, enable_file_logging=False)
    assert manager.end_session() is True


def test_end_session_success(fake_executable: Path, mock_controller: MagicMock, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test successful session end."""
    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    def controller_factory(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        # is_alive called: during verify (2 times), during cleanup (1 time) = 3 total
        # During verify: True, True (check alive, verify still alive)
        # After close: False (verify cleanup)
        mock.is_alive.side_effect = [True, True, False]
        mock.close.return_value = None
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_factory,
    )

    manager = SessionManager(fake_executable, enable_file_logging=False)
    manager.start_session()
    result = manager.end_session()

    assert result is True
    assert manager.controller is None


def test_end_session_cleanup_verification_fails(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test end_session detects cleanup failure."""
    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    def controller_wont_die(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        mock.is_alive.return_value = True  # Never dies
        mock.close.return_value = None
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_wont_die,
    )

    manager = SessionManager(fake_executable, enable_file_logging=False)
    manager.start_session()
    result = manager.end_session()

    assert result is False  # Cleanup verification failed


def test_is_active(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test is_active returns correct status."""
    manager = SessionManager(fake_executable, enable_file_logging=False)
    assert manager.is_active() is False

    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    def controller_factory(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        mock.is_alive.return_value = True
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_factory,
    )

    manager.start_session()
    assert manager.is_active() is True


def test_context_manager_success(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test SessionManager as context manager with successful operation."""
    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    def controller_factory(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        # is_alive called during: verify (2x), is_active check (1x), cleanup (1x) = 4 total
        mock.is_alive.side_effect = [True, True, True, False]
        mock.close.return_value = None
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_factory,
    )

    with SessionManager(fake_executable, enable_file_logging=False) as manager:
        assert manager.is_active() is True

    # Cleanup should have been called
    assert manager.controller is None


def test_context_manager_start_failure(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test context manager raises exception on start failure."""

    def failing_controller(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.side_effect = RuntimeError("Spawn failed")
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        failing_controller,
    )

    with pytest.raises(RuntimeError):
        with SessionManager(fake_executable, enable_file_logging=False) as manager:
            pass


def test_context_manager_exception_still_cleans_up(fake_executable: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Test context manager cleans up even when exception occurs inside context."""
    monkeypatch.setattr("cddai.execution.session_manager.time.sleep", lambda _: None)

    def controller_factory(cdda_path: Path | str) -> MagicMock:
        mock = MagicMock(spec=TerminalController)
        mock.spawn_game.return_value = None
        # is_alive called during: verify (2x), exception cleanup (1x) = 3 total
        mock.is_alive.side_effect = [True, True, False]
        mock.close.return_value = None
        return mock

    monkeypatch.setattr(
        "cddai.execution.session_manager.TerminalController",
        controller_factory,
    )

    manager = None
    with pytest.raises(ValueError):
        with SessionManager(fake_executable, enable_file_logging=False) as mgr:
            manager = mgr
            raise ValueError("Test exception")

    # Cleanup should still have been called
    assert manager.controller is None
