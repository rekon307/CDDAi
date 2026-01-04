import logging
import signal
import sys
import types
from pathlib import Path
from typing import Callable, Optional

import pytest

if "pexpect" not in sys.modules:
    pexpect_stub = types.ModuleType("pexpect")

    class TimeoutError(Exception):
        """Fallback timeout exception used when pexpect is unavailable."""

    def _spawn_placeholder(*args, **kwargs):
        raise NotImplementedError("pexpect.spawn stub must be patched during tests")

    pexpect_stub.TIMEOUT = TimeoutError
    pexpect_stub.EOF = object()
    pexpect_stub.spawn = _spawn_placeholder
    sys.modules["pexpect"] = pexpect_stub

import pexpect

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from cddai.execution.terminal_controller import (  # noqa: E402
    HANG_TIMEOUT_SECONDS,
    TERMINAL_COLUMNS,
    TERMINAL_ROWS,
    TerminalController,
)


@pytest.fixture()
def fake_executable(tmp_path: Path) -> Path:
    path = tmp_path / "cataclysm"
    path.write_text("#!/bin/bash\nexit 0\n")
    path.chmod(0o755)
    return path


@pytest.fixture(autouse=True)
def disable_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "cddai.execution.terminal_controller.time.sleep",
        lambda _seconds: None,
    )


@pytest.fixture()
def process_factory() -> Callable[..., "DummyProcess"]:
    class DummyProcess:
        def __init__(
            self, *, alive: bool = True, raise_on_expect=None, exitstatus: Optional[int] = None
        ) -> None:
            self.alive = alive
            self.raise_on_expect = raise_on_expect
            self.exitstatus = exitstatus
            self.setwinsize_calls: list[tuple[int, int]] = []
            self.sent: list[str] = []
            self.expect_calls: list[tuple[object, dict]] = []
            self.killed_with: list[object] = []

        def setwinsize(self, rows: int, cols: int) -> None:
            self.setwinsize_calls.append((rows, cols))

        def send(self, value: str) -> None:
            self.sent.append(value)

        def isalive(self) -> bool:
            return self.alive

        def expect(self, pattern, timeout: int) -> int:
            self.expect_calls.append((pattern, {"timeout": timeout}))
            if self.raise_on_expect:
                raise self.raise_on_expect
            self.alive = False
            return 0

        def kill(self, sig) -> None:
            self.killed_with.append(sig)
            self.alive = False

    def factory(
        *, alive: bool = True, raise_on_expect=None, exitstatus: Optional[int] = None
    ) -> DummyProcess:
        return DummyProcess(alive=alive, raise_on_expect=raise_on_expect, exitstatus=exitstatus)

    return factory


def test_init_missing_executable(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist"
    with pytest.raises(FileNotFoundError):
        TerminalController(missing)


def test_init_non_executable(tmp_path: Path) -> None:
    path = tmp_path / "cataclysm"
    path.write_text("echo hi\n")
    path.chmod(0o644)
    with pytest.raises(PermissionError):
        TerminalController(path)


def test_spawn_game_success(
    fake_executable: Path,
    monkeypatch: pytest.MonkeyPatch,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    process = process_factory()

    def fake_spawn(*args, **kwargs):
        return process

    monkeypatch.setattr(
        "cddai.execution.terminal_controller.pexpect.spawn",
        fake_spawn,
    )

    controller = TerminalController(fake_executable)
    controller.spawn_game()

    assert controller.process is process
    assert process.setwinsize_calls == [(TERMINAL_ROWS, TERMINAL_COLUMNS)]


def test_spawn_game_failure(
    fake_executable: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_spawn(*args, **kwargs):
        raise RuntimeError("spawn failed")

    monkeypatch.setattr(
        "cddai.execution.terminal_controller.pexpect.spawn",
        fake_spawn,
    )

    controller = TerminalController(fake_executable)
    with pytest.raises(RuntimeError):
        controller.spawn_game()
    assert controller.process is None


def test_send_keypress_invalid(
    fake_executable: Path, caplog: pytest.LogCaptureFixture
) -> None:
    controller = TerminalController(fake_executable)
    with caplog.at_level(logging.WARNING):
        result = controller.send_keypress("#")  # Story 2.6: Use # instead of @ (@ is now valid for CDDA menus)
    assert result is False
    assert any("Invalid keypress rejected" in record.message for record in caplog.records)


def test_send_keypress_dead_process(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    caplog: pytest.LogCaptureFixture,
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=False)
    with caplog.at_level(logging.WARNING):
        result = controller.send_keypress("a")
    assert result is False
    assert any("not alive" in record.message for record in caplog.records)


def test_send_keypress_success(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    result = controller.send_keypress("a")

    assert result is True
    assert process.sent == ["a"]


def test_is_alive(fake_executable: Path, process_factory: Callable[..., "DummyProcess"]) -> None:
    controller = TerminalController(fake_executable)
    assert controller.is_alive() is False

    controller.process = process_factory()
    assert controller.is_alive() is True


def test_close_clean_exit(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    controller.close()

    assert process.sent[:2] == ["Q", "y"]
    assert controller.process is None


def test_close_timeout(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    timeout_error = pexpect.TIMEOUT("timeout")
    process = process_factory(raise_on_expect=timeout_error)
    controller.process = process

    controller.close()

    assert process.killed_with == [signal.SIGTERM]
    assert controller.process is None


def test_close_without_process(fake_executable: Path) -> None:
    controller = TerminalController(fake_executable)
    controller.close()
    assert controller.process is None


def test_restart_invokes_close_and_spawn(
    fake_executable: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    controller = TerminalController(fake_executable)

    close_called = False
    spawn_called = False

    def fake_close() -> None:
        nonlocal close_called
        close_called = True

    def fake_spawn() -> None:
        nonlocal spawn_called
        spawn_called = True

    monkeypatch.setattr(controller, "close", fake_close)
    monkeypatch.setattr(controller, "spawn_game", fake_spawn)

    controller.restart()

    assert close_called is True
    assert spawn_called is True


def test_get_exit_status_no_process(fake_executable: Path) -> None:
    controller = TerminalController(fake_executable)
    assert controller.get_exit_status() is None


def test_get_exit_status_alive_process(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=True)
    assert controller.get_exit_status() is None


def test_get_exit_status_dead_process_with_code(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=False, exitstatus=42)
    assert controller.get_exit_status() == 42


def test_check_health_healthy_process(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=True)
    is_healthy, message = controller.check_health()
    assert is_healthy is True
    assert message == ""


def test_check_health_crashed_process_with_exit_code(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    caplog: pytest.LogCaptureFixture,
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=False, exitstatus=1)

    with caplog.at_level(logging.ERROR):
        is_healthy, message = controller.check_health()

    assert is_healthy is False
    assert "crashed with exit code 1" in message
    assert any("crashed with exit code 1" in record.message for record in caplog.records)


def test_check_health_crashed_process_no_exit_code(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    caplog: pytest.LogCaptureFixture,
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=False, exitstatus=None)

    with caplog.at_level(logging.ERROR):
        is_healthy, message = controller.check_health()

    assert is_healthy is False
    assert "not running" in message
    assert any("not running" in record.message for record in caplog.records)


def test_check_health_timeout_detected(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory(alive=True)
    # Simulate timeout by setting last_activity_time in the past
    controller.last_activity_time = 0.0

    with caplog.at_level(logging.WARNING):
        is_healthy, message = controller.check_health()

    assert is_healthy is False
    assert "hang detected" in message.lower()
    assert any("hang detected" in record.message.lower() for record in caplog.records)


def test_send_keypress_updates_activity_time(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    controller = TerminalController(fake_executable)
    controller.process = process_factory()

    initial_time = controller.last_activity_time
    # Mock time.time to return a different value
    fake_time = initial_time + 5.0
    monkeypatch.setattr("cddai.execution.terminal_controller.time.time", lambda: fake_time)

    controller.send_keypress("a")

    assert controller.last_activity_time == fake_time


def test_spawn_game_resets_activity_time(
    fake_executable: Path,
    monkeypatch: pytest.MonkeyPatch,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    controller = TerminalController(fake_executable)
    old_time = controller.last_activity_time

    fake_time = old_time + 10.0
    monkeypatch.setattr("cddai.execution.terminal_controller.time.time", lambda: fake_time)
    monkeypatch.setattr(
        "cddai.execution.terminal_controller.pexpect.spawn",
        lambda *args, **kwargs: process_factory(),
    )

    controller.spawn_game()

    assert controller.last_activity_time == fake_time


def test_send_keypress_special_characters_valid(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    """Test that special characters like newline and space are accepted."""
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    assert controller.send_keypress(" ") is True
    assert controller.send_keypress("\n") is True
    assert process.sent == [" ", "\n"]


def test_send_keypress_multiple_invalid_attempts_continue(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test that system continues after multiple invalid keypress attempts."""
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    with caplog.at_level(logging.WARNING):
        # Try multiple invalid keys (Story 2.6: Use chars not in VALID_KEYS)
        assert controller.send_keypress("#") is False
        assert controller.send_keypress("$") is False
        assert controller.send_keypress("^") is False
        # Then try a valid key
        assert controller.send_keypress("a") is True

    # Verify only the valid key was sent
    assert process.sent == ["a"]
    # Verify warnings were logged
    assert sum(1 for r in caplog.records if "Invalid keypress rejected" in r.message) == 3


def test_send_keypress_unicode_rejected(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Test that unicode/special symbols are rejected gracefully."""
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    with caplog.at_level(logging.WARNING):
        assert controller.send_keypress("€") is False
        assert controller.send_keypress("™") is False

    assert process.sent == []
    assert any("Invalid keypress rejected" in record.message for record in caplog.records)


def test_send_keypress_translates_knowledge_base_keys(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    """Test that knowledge base key names are translated to terminal sequences (Story 2.3 Task 6)."""
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    # Test RETURN → \n
    assert controller.send_keypress("RETURN") is True
    assert process.sent[-1] == "\n"

    # Test Esc → \x1b
    assert controller.send_keypress("Esc") is True
    assert process.sent[-1] == "\x1b"

    # Test Up Arrow → \x1b[A
    assert controller.send_keypress("Up Arrow") is True
    assert process.sent[-1] == "\x1b[A"

    # Test Down Arrow → \x1b[B
    assert controller.send_keypress("Down Arrow") is True
    assert process.sent[-1] == "\x1b[B"

    # Verify all 4 keys were sent
    assert len(process.sent) == 4


def test_send_keypress_regular_keys_still_work(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    """Test that regular single-character keys still work after adding translation (Story 2.3 Task 6)."""
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    # Test regular alphanumeric keys pass through unchanged
    assert controller.send_keypress("a") is True
    assert process.sent[-1] == "a"

    assert controller.send_keypress("Z") is True
    assert process.sent[-1] == "Z"

    assert controller.send_keypress("5") is True
    assert process.sent[-1] == "5"

    assert controller.send_keypress(" ") is True
    assert process.sent[-1] == " "

    assert len(process.sent) == 4


def test_send_keypress_all_special_keys_translate(
    fake_executable: Path,
    process_factory: Callable[..., "DummyProcess"],
) -> None:
    """Test all 14 special keys from knowledge base translate correctly (Story 2.3 Task 6)."""
    controller = TerminalController(fake_executable)
    process = process_factory()
    controller.process = process

    special_keys = {
        "RETURN": "\n",
        "Esc": "\x1b",
        "Tab": "\t",
        "BACKTAB": "\x1b[Z",
        "Up Arrow": "\x1b[A",
        "Down Arrow": "\x1b[B",
        "Right Arrow": "\x1b[C",
        "Left Arrow": "\x1b[D",
        "Home": "\x1b[H",
        "End": "\x1b[F",
        "Page Up": "\x1b[5~",
        "Page Down": "\x1b[6~",
        "F1": "\x1bOP",
        "F5": "\x1b[15~",
    }

    for kb_name, expected_sequence in special_keys.items():
        result = controller.send_keypress(kb_name)
        assert result is True, f"Failed to send {kb_name}"
        assert process.sent[-1] == expected_sequence, f"{kb_name} translated to {process.sent[-1]!r}, expected {expected_sequence!r}"

    assert len(process.sent) == 14
