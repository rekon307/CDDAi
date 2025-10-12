import logging
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

if "pexpect" not in sys.modules:
    pexpect_stub = types.ModuleType("pexpect")

    class TimeoutError(Exception):
        """Fallback timeout exception when pexpect is unavailable."""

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

from cddai.execution.terminal_controller import TerminalController  # noqa: E402
from cddai.perception.screen_capture import ScreenCapture  # noqa: E402


@pytest.fixture()
def fake_executable(tmp_path: Path) -> Path:
    """Create an executable placeholder for TerminalController construction."""
    path = tmp_path / "cataclysm"
    path.write_text("#!/bin/bash\nexit 0\n")
    path.chmod(0o755)
    return path


@pytest.fixture(autouse=True)
def disable_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    """Prevent real sleeps to keep tests fast and deterministic."""
    monkeypatch.setattr("cddai.perception.screen_capture.time.sleep", lambda _seconds: None)


def _monotonic_counter(step: float = 0.05):
    """Generate a perf_counter replacement that advances by step seconds per call."""
    current = 0.0

    def _next() -> float:
        nonlocal current
        value = current
        current += step
        return value

    return _next


class SnapshotProcess:
    """Process stub that advances frames only when expect is invoked."""

    def __init__(self, frames: list[str]):
        self._frames = frames or [""]
        self._index = 0
        self.before = self._frames[self._index]
        self.expect_calls = 0

    def expect(self, patterns, timeout: float) -> int:
        self.expect_calls += 1
        if self._index + 1 < len(self._frames):
            self._index += 1
            self.before = self._frames[self._index]
        if isinstance(patterns, list) and pexpect.TIMEOUT in patterns:
            return patterns.index(pexpect.TIMEOUT)
        raise pexpect.TIMEOUT("pattern not matched")


class FlappingProcess:
    """Process stub that continually changes output."""

    def __init__(self) -> None:
        self._reads = 0
        self.before = "frame-0"

    def expect(self, patterns, timeout: float) -> int:
        self._reads += 1
        self.before = f"frame-{self._reads}"
        if isinstance(patterns, list) and pexpect.TIMEOUT in patterns:
            return patterns.index(pexpect.TIMEOUT)
        raise pexpect.TIMEOUT("pattern not matched")


class StaticProcess:
    """Process stub with fixed output used for capture tests."""

    def __init__(self, value: str):
        self.before = value
        self.expect_calls = 0

    def expect(self, patterns, timeout: float) -> int:
        self.expect_calls += 1
        if isinstance(patterns, list) and pexpect.TIMEOUT in patterns:
            return patterns.index(pexpect.TIMEOUT)
        raise pexpect.TIMEOUT("pattern not matched")


def test_wait_for_stable_output_detects_stability(monkeypatch: pytest.MonkeyPatch) -> None:
    process = SnapshotProcess(["", "frame-1", "frame-1", "frame-1"])
    controller = SimpleNamespace(process=process)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]

    monkeypatch.setattr(
        "cddai.perception.screen_capture.time.perf_counter",
        _monotonic_counter(step=0.05),
    )

    assert capture._wait_for_stable_output(timeout_ms=500) is True
    assert process.expect_calls > 0


def test_wait_for_stable_output_times_out(monkeypatch: pytest.MonkeyPatch) -> None:
    process = FlappingProcess()
    controller = SimpleNamespace(process=process)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]

    monkeypatch.setattr(
        "cddai.perception.screen_capture.time.perf_counter",
        _monotonic_counter(step=0.05),
    )

    assert capture._wait_for_stable_output(timeout_ms=500) is False
    assert process._reads > 0


def test_wait_for_stable_output_pumps_process(monkeypatch: pytest.MonkeyPatch) -> None:
    process = SnapshotProcess(["frame-0", "frame-1", "frame-1"])
    controller = SimpleNamespace(process=process)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]

    monkeypatch.setattr(
        "cddai.perception.screen_capture.time.perf_counter",
        _monotonic_counter(step=0.05),
    )

    assert capture._wait_for_stable_output(timeout_ms=500) is True
    assert process.before == "frame-1"
    assert process.expect_calls >= 2


def test_capture_screen_returns_stable_output(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    process = StaticProcess("Health: 100")
    controller = SimpleNamespace(process=process)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]

    monkeypatch.setattr(
        ScreenCapture,
        "_wait_for_stable_output",
        lambda self, timeout_ms=500: True,
    )

    caplog.set_level(logging.DEBUG)
    result = capture.capture_screen()

    assert result == "Health: 100"
    assert capture._last_capture == "Health: 100"
    assert "Captured" in caplog.text


def test_capture_screen_warns_on_timeout(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    process = StaticProcess("partial data")
    controller = SimpleNamespace(process=process)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]

    monkeypatch.setattr(
        ScreenCapture,
        "_wait_for_stable_output",
        lambda self, timeout_ms=500: False,
    )

    caplog.set_level(logging.WARNING)
    result = capture.capture_screen()

    assert result == "partial data"
    assert capture._last_capture == "partial data"
    assert "timeout" in caplog.text.lower()


def test_capture_screen_returns_cached_when_no_process(caplog: pytest.LogCaptureFixture) -> None:
    controller = SimpleNamespace(process=None)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]
    capture._last_capture = "previous frame"

    caplog.set_level(logging.WARNING)
    result = capture.capture_screen()

    assert result == "previous frame"
    assert capture._last_capture == "previous frame"
    assert "without an active terminal process" in caplog.text


def test_capture_screen_returns_last_capture_on_empty_buffer(monkeypatch: pytest.MonkeyPatch) -> None:
    process = StaticProcess("")
    controller = SimpleNamespace(process=process)
    capture = ScreenCapture(controller)  # type: ignore[arg-type]
    capture._last_capture = "cached frame"

    monkeypatch.setattr(
        ScreenCapture,
        "_wait_for_stable_output",
        lambda self, timeout_ms=500: True,
    )

    result = capture.capture_screen()

    assert result == "cached frame"
    assert capture._last_capture == "cached frame"


def test_strip_ansi_codes_removes_sequences(fake_executable: Path) -> None:
    controller = TerminalController(fake_executable)
    controller.process = StaticProcess("")  # type: ignore[assignment]
    capture = ScreenCapture(controller)

    text = "\033[32mHealth: 100\033[0m  Status: \033[31mInjured\033[0m"
    cleaned = capture.strip_ansi_codes(text)

    assert cleaned == "Health: 100  Status: Injured"


def test_strip_ansi_codes_passthrough_plain_text(fake_executable: Path) -> None:
    controller = TerminalController(fake_executable)
    controller.process = StaticProcess("")  # type: ignore[assignment]
    capture = ScreenCapture(controller)

    assert capture.strip_ansi_codes("Plain text") == "Plain text"
