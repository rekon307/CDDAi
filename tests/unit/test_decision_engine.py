from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.cddai.decision.decision_engine import DecisionEngine
from src.cddai.models.game_state import GameState


def build_state(**overrides) -> GameState:
    base = dict(
        health=100,
        thirst="Thirsty",
        hunger="Hungry",
        fatigue="Tired",
        morale=5,
        location="Shelter",
        ui_state=None,
        visible_items=["water"],
        visible_threats=["zombie"],
        world_time=0,
        turn_number=0,
    )
    base.update(overrides)
    return GameState(**base)


@pytest.fixture
def engine() -> DecisionEngine:
    terminal = MagicMock()
    screen_capture = MagicMock()
    screen_parser = MagicMock()
    json_reader = MagicMock()
    state_composer = MagicMock()
    knowledge_base = MagicMock()
    context_analyzer = MagicMock()
    ai_interface = MagicMock()
    goal_manager = MagicMock()
    decision_logger = MagicMock()

    # Configure pipeline mocks
    screen_capture.capture_screen.return_value = "Location: Shelter"
    screen_capture.strip_ansi_codes.return_value = "Location: Shelter"
    screen_parser.parse_state.return_value = {"location": "Shelter"}
    json_reader.read_save_file.return_value = {}
    state_composer.compose_state.return_value = build_state()
    goal_manager.is_complete.return_value = False
    context_analyzer.analyze_situation.return_value = ["general_survival"]
    knowledge_base.load_knowledge.return_value = "Knowledge text"
    ai_interface.query_claude.return_value = {"action": "e", "reasoning": "Check water"}
    terminal.send_keypress.return_value = True

    decision_logger.start_session.return_value = None

    engine = DecisionEngine(
        terminal=terminal,
        screen_capture=screen_capture,
        screen_parser=screen_parser,
        json_reader=json_reader,
        state_composer=state_composer,
        knowledge_base=knowledge_base,
        context_analyzer=context_analyzer,
        ai_interface=ai_interface,
        goal_manager=goal_manager,
        decision_logger=decision_logger,
    )
    return engine


def test_get_current_state_runs_pipeline(engine: DecisionEngine) -> None:
    state = engine.get_current_state()
    assert isinstance(state, GameState)
    engine.screen_capture.capture_screen.assert_called_once()
    engine.screen_parser.parse_state.assert_called_once()
    engine.json_reader.read_save_file.assert_called_once()
    engine.state_composer.compose_state.assert_called_once()


def test_run_session_executes_loop(engine: DecisionEngine, capsys: pytest.CaptureFixture[str]) -> None:
    engine.goal_manager.is_complete.side_effect = [False, True]

    engine.run_session("Survive 3 Days", max_turns=5)

    assert engine.terminal.send_keypress.called
    assert engine.decision_logger.log_decision.called


def test_run_session_handles_keyboard_interrupt(engine: DecisionEngine) -> None:
    engine.goal_manager.is_complete.side_effect = KeyboardInterrupt()

    engine.run_session("Survive 3 Days", max_turns=1)

    # Should still produce summary and not raise
    engine.decision_logger.log_decision.assert_not_called()


def test_decision_engine_latency_below_threshold(
    engine: DecisionEngine, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    turns = 20
    latencies = [i * 0.1 for i in range(turns * 2 + 1)]
    sequence = iter(latencies)

    monkeypatch.setattr(
        "src.cddai.decision.decision_engine.time.perf_counter",
        lambda: next(sequence),
    )

    states = [build_state(turn_number=i, world_time=i * 10) for i in range(turns)]
    engine.state_composer.compose_state.side_effect = states
    engine.goal_manager.is_complete.side_effect = [False] * turns

    with caplog.at_level("WARNING"):
        engine.run_session("Survive 3 Days", max_turns=turns)

    assert len(engine._latency_samples) == turns
    assert max(engine._latency_samples) < 5000
    average_latency = sum(engine._latency_samples) / turns
    assert average_latency < 5000
    assert "Decision latency exceeded" not in caplog.text


def test_decision_engine_logs_errors(engine: DecisionEngine) -> None:
    engine.ai_interface.query_claude.side_effect = RuntimeError("claude failure")

    with pytest.raises(RuntimeError):
        engine.run_session("Survive 3 Days", max_turns=1)

    engine.decision_logger.log_error.assert_called_once()


def test_decision_engine_enforces_average_latency_sla(
    engine: DecisionEngine, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that average latency SLA violations are logged (Story 2.3 Task 6, AC9)."""
    turns = 5
    # Simulate high latency: each turn takes 6 seconds (6000ms)
    # perf_counter is called twice per turn (start and end), so provide turns * 2 + 1 values
    latencies = [i * 6.0 for i in range(turns * 2 + 1)]  # 0, 6.0, 12.0, 18.0, etc.
    sequence = iter(latencies)

    monkeypatch.setattr(
        "src.cddai.decision.decision_engine.time.perf_counter",
        lambda: next(sequence),
    )

    states = [build_state(turn_number=i, world_time=i * 10) for i in range(turns)]
    engine.state_composer.compose_state.side_effect = states
    engine.goal_manager.is_complete.side_effect = [False] * turns

    with caplog.at_level("ERROR"):
        engine.run_session("Survive 3 Days", max_turns=turns)

    # Verify SLA violation was logged
    assert "LATENCY SLA VIOLATION" in caplog.text
    assert "NFR002" in caplog.text

    # Verify decision_logger.log_error was called with latency_sla_violation
    assert engine.decision_logger.log_error.call_count >= 1
    error_calls = [call for call in engine.decision_logger.log_error.call_args_list
                   if call[0][0] == "latency_sla_violation"]
    assert len(error_calls) >= 1, "Expected latency_sla_violation error to be logged"

    # Verify average latency indeed exceeds threshold
    average_latency = sum(engine._latency_samples) / len(engine._latency_samples)
    assert average_latency > 5000, f"Expected average latency > 5000ms, got {average_latency}ms"


def test_decision_engine_no_sla_violation_on_low_latency(
    engine: DecisionEngine, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Test that no SLA violation is logged when average latency is acceptable (Story 2.3 Task 6)."""
    turns = 5
    # Simulate acceptable latency: each turn takes 2 seconds (2000ms)
    # perf_counter is called twice per turn (start and end), so provide turns * 2 + 1 values
    latencies = [i * 2.0 for i in range(turns * 2 + 1)]  # 0, 2.0, 4.0, 6.0, etc.
    sequence = iter(latencies)

    monkeypatch.setattr(
        "src.cddai.decision.decision_engine.time.perf_counter",
        lambda: next(sequence),
    )

    states = [build_state(turn_number=i, world_time=i * 10) for i in range(turns)]
    engine.state_composer.compose_state.side_effect = states
    engine.goal_manager.is_complete.side_effect = [False] * turns

    with caplog.at_level("ERROR"):
        engine.run_session("Survive 3 Days", max_turns=turns)

    # Verify NO SLA violation was logged
    assert "LATENCY SLA VIOLATION" not in caplog.text

    # Verify average latency is acceptable
    average_latency = sum(engine._latency_samples) / len(engine._latency_samples)
    assert average_latency <= 5000, f"Expected average latency <= 5000ms, got {average_latency}ms"


def test_inventory_ui_override_sends_escape(engine: DecisionEngine) -> None:
    states = [
        build_state(turn_number=i, ui_state="inventory_organization")
        for i in range(3)
    ]
    engine.state_composer.compose_state.side_effect = states
    engine.goal_manager.is_complete.side_effect = [False, False, False]
    engine.ai_interface.query_claude.side_effect = [
        {"action": "e", "reasoning": "examine"},
        {"action": "e", "reasoning": "examine"},
    ]

    engine.run_session("Survive 3 Days", max_turns=3)

    # Override should handle menu without querying Claude again after first attempts.
    assert engine.ai_interface.query_claude.call_count == 0
    assert engine.terminal.send_keypress.call_args_list[-1][0][0] == "Esc"
