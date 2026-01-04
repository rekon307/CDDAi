"""Integration tests for decision logging with DecisionEngine."""

from __future__ import annotations

import json
import time
from pathlib import Path
from unittest.mock import MagicMock

from src.cddai.decision.decision_engine import DecisionEngine
from src.cddai.logging.decision_logger import DecisionLogger
from src.cddai.models.game_state import GameState


def build_mock_state(turn: int) -> GameState:
    """Create a mock GameState for testing."""
    return GameState(
        health=95 - turn,  # Simulate degradation
        thirst="Thirsty" if turn % 3 == 0 else "Hydrated",
        hunger="Hungry" if turn % 5 == 0 else "Full",
        fatigue="Tired",
        morale=50,
        location=f"Location_{turn}",
        visible_items=[f"item_{turn}"],
        visible_threats=[],
        world_time=turn * 10,
        turn_number=turn,
    )


def test_decision_logging_ten_turn_session(tmp_path: Path) -> None:
    """
    Run a 10-turn mock session and verify all decisions are logged.

    Tests AC #1, #2, #3, #4.
    """
    # Create mocked dependencies
    decision_logger = DecisionLogger(tmp_path)

    terminal = MagicMock()
    terminal.send_keypress.return_value = True

    screen_capture = MagicMock()
    screen_capture.capture_screen.return_value = "mock_screen"
    screen_capture.strip_ansi_codes.return_value = "clean_screen"

    screen_parser = MagicMock()
    screen_parser.parse_state.return_value = {}

    json_reader = MagicMock()
    json_reader.read_save_file.return_value = {}

    state_composer = MagicMock()

    knowledge_base = MagicMock()
    knowledge_base.load_knowledge.return_value = "mock_knowledge"

    context_analyzer = MagicMock()
    context_analyzer.analyze_situation.return_value = ["test_tag"]

    ai_interface = MagicMock()

    goal_manager = MagicMock()
    goal_manager.is_complete.return_value = False
    goal_manager.get_progress.return_value = "In progress"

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

    # Mock state_composer to return different states each turn
    states = [build_mock_state(i) for i in range(10)]
    state_composer.compose_state.side_effect = states

    # Mock AI responses
    ai_interface.query_claude.side_effect = [
        {"action": "w", "reasoning": f"Move north turn {i}"}
        for i in range(10)
    ]

    # Run 10-turn session
    try:
        engine.run_session(goal="Test goal", max_turns=10)
    except StopIteration:
        # state_composer.compose_state exhausted, which is expected
        pass

    # Verify log file was created
    assert decision_logger.current_session_file is not None
    assert decision_logger.current_session_file.exists()

    # Read and validate log entries
    with decision_logger.current_session_file.open("r", encoding="utf-8") as f:
        lines = f.readlines()

    assert len(lines) == 10, f"Expected 10 log entries, got {len(lines)}"

    # Validate each entry
    for idx, line in enumerate(lines):
        entry = json.loads(line)

        # Verify required fields (AC #1, #3, #4)
        assert "turn" in entry
        assert "timestamp" in entry
        assert "execution_time_ms" in entry
        assert "action" in entry
        assert "reasoning" in entry
        assert "context_tags" in entry
        assert "game_time_minutes" in entry
        assert "state_snapshot" in entry

        # Verify state snapshot fields (AC #4)
        snapshot = entry["state_snapshot"]
        assert "health" in snapshot
        assert "thirst" in snapshot
        assert "hunger" in snapshot
        assert "location" in snapshot
        assert "visible_items" in snapshot
        assert "visible_threats" in snapshot

        # Verify data correctness
        assert entry["turn"] == idx
        assert entry["action"] == "w"
        assert snapshot["location"] == f"Location_{idx}"


def test_decision_logging_performance_overhead(tmp_path: Path) -> None:
    """
    Measure logging performance overhead (<100ms per log).

    Tests AC #6.
    """
    decision_logger = DecisionLogger(tmp_path)
    decision_logger.start_session()

    state = build_mock_state(0)

    # Measure logging time for multiple iterations
    timings = []
    for i in range(20):
        start = time.perf_counter()
        decision_logger.log_decision(
            turn=i,
            state=state,
            context_tags=["performance_test"],
            reasoning=f"Performance test iteration {i}",
            action="e",
            execution_time_ms=1000,  # Simulated decision time
        )
        elapsed_ms = (time.perf_counter() - start) * 1000
        timings.append(elapsed_ms)

    # Calculate average overhead
    avg_overhead = sum(timings) / len(timings)
    max_overhead = max(timings)

    # AC #6: Logging overhead should be <100ms
    assert avg_overhead < 100, f"Average logging overhead {avg_overhead:.2f}ms exceeds 100ms"
    assert max_overhead < 200, f"Max logging overhead {max_overhead:.2f}ms is excessive"

    print(f"Logging performance: avg={avg_overhead:.2f}ms, max={max_overhead:.2f}ms")


def test_decision_logging_file_is_parseable_after_session(tmp_path: Path) -> None:
    """
    Verify log file is readable and parseable after session completion.

    Tests AC #3.
    """
    decision_logger = DecisionLogger(tmp_path)
    decision_logger.start_session()

    # Write some entries
    state = build_mock_state(0)
    for i in range(5):
        decision_logger.log_decision(
            turn=i,
            state=state,
            context_tags=["tag1", "tag2"],
            reasoning="Test reasoning",
            action="n",
            execution_time_ms=500,
        )

    # Verify file is valid JSONL
    log_file = decision_logger.current_session_file
    with log_file.open("r", encoding="utf-8") as f:
        for line in f:
            entry = json.loads(line)  # Should not raise
            assert isinstance(entry, dict)
            assert "turn" in entry


def test_decision_logging_error_entries(tmp_path: Path) -> None:
    """
    Test that errors are logged with correct format.

    Tests AC #7.
    """
    decision_logger = DecisionLogger(tmp_path)
    decision_logger.start_session()

    # Log a decision, then an error
    state = build_mock_state(0)
    decision_logger.log_decision(
        turn=1,
        state=state,
        context_tags=["error_test"],
        reasoning="Before error",
        action="e",
        execution_time_ms=300,
    )

    decision_logger.log_error("ai_failure", "Claude API timeout")

    # Verify both entries exist
    with decision_logger.current_session_file.open("r", encoding="utf-8") as f:
        entries = [json.loads(line) for line in f]

    assert len(entries) == 2
    assert entries[0]["turn"] == 1
    assert entries[1]["type"] == "error"
    assert entries[1]["error_type"] == "ai_failure"
    assert entries[1]["message"] == "Claude API timeout"
    assert "timestamp" in entries[1]
