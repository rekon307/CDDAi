"""Integration test for a complete 50-turn autonomous session."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from cddai.decision.ai_interface import AIInterface
from cddai.decision.decision_engine import DecisionEngine
from cddai.decision.goal_manager import GoalManager
from cddai.execution.terminal_controller import TerminalController
from cddai.knowledge.context_analyzer import ContextAnalyzer
from cddai.knowledge.knowledge_base import KnowledgeBase
from cddai.logging.decision_logger import DecisionLogger
from cddai.models.game_state import GameState
from cddai.perception.json_reader import JSONReader
from cddai.perception.screen_capture import ScreenCapture
from cddai.perception.screen_parser import ScreenParser
from cddai.perception.state_composer import StateComposer


def build_fixture_state(turn: int = 0, world_time: int = 0) -> GameState:
    """Create a GameState fixture for testing."""
    return GameState(
        health=90,
        thirst="Thirsty",
        hunger="Hungry",
        fatigue="Tired",
        morale=5,
        location="Shelter",
        visible_items=["water", "food"],
        visible_threats=["zombie"],
        world_time=world_time,
        turn_number=turn,
    )


@pytest.fixture
def mock_components(tmp_path: Path):
    """Provide mocked and real components for integration testing."""
    # Mocked components (infrastructure)
    terminal = MagicMock(spec=TerminalController)
    screen_capture = MagicMock(spec=ScreenCapture)
    screen_parser = MagicMock(spec=ScreenParser)
    json_reader = MagicMock(spec=JSONReader)
    state_composer = MagicMock(spec=StateComposer)
    ai_interface = MagicMock(spec=AIInterface)

    # Mock behavior
    screen_capture.capture_screen.return_value = "Screen content"
    screen_capture.strip_ansi_codes.return_value = "Cleaned screen"
    screen_parser.parse_state.return_value = {
        "health": 90,
        "location": "Shelter",
        "visible_items": ["water", "food"],
    }
    json_reader.read_save_file.return_value = {"world_time": 0, "inventory": []}
    terminal.send_keypress.return_value = True

    # AI returns simple actions
    ai_interface.query_claude.return_value = {
        "action": ".",
        "reasoning": "Wait and observe surroundings",
    }

    # Real components (decision logic)
    knowledge_base = KnowledgeBase(knowledge_path=tmp_path / "kb")
    context_analyzer = ContextAnalyzer()
    goal_manager = GoalManager()
    decision_logger = DecisionLogger(log_dir=tmp_path / "logs")

    # Create dummy knowledge directory
    (tmp_path / "kb").mkdir(parents=True, exist_ok=True)

    return {
        "terminal": terminal,
        "screen_capture": screen_capture,
        "screen_parser": screen_parser,
        "json_reader": json_reader,
        "state_composer": state_composer,
        "knowledge_base": knowledge_base,
        "context_analyzer": context_analyzer,
        "ai_interface": ai_interface,
        "goal_manager": goal_manager,
        "decision_logger": decision_logger,
    }


def test_50_turn_session_with_mocks(mock_components, tmp_path: Path, capsys) -> None:
    """
    Integration test: Run a 50-turn session with mocked infrastructure.

    Validates:
    - AC#12: 50-turn session completes successfully with valid logs
    - Decision log file is created
    - Log contains 50 valid JSONL entries
    - Final summary displays correctly
    """
    # Build engine
    engine = DecisionEngine(**mock_components)

    # Configure mock to generate states with incrementing world_time
    state_sequence = [build_fixture_state(turn=i, world_time=i * 10) for i in range(50)]
    mock_components["state_composer"].compose_state.side_effect = state_sequence

    # Run 50-turn session
    engine.run_session(goal="survive 3 days", max_turns=50)

    # Verify decision logger was started
    assert mock_components["decision_logger"].current_session_file is not None
    log_file = mock_components["decision_logger"].current_session_file
    assert log_file.exists(), "Decision log file should exist after session"

    # Verify 50 decisions were logged
    with log_file.open("r", encoding="utf-8") as handle:
        log_lines = handle.readlines()

    assert len(log_lines) == 50, f"Expected 50 log entries, got {len(log_lines)}"

    # Verify JSONL format and required fields
    for i, line in enumerate(log_lines):
        entry = json.loads(line)
        assert "turn" in entry, f"Entry {i} missing 'turn' field"
        assert "timestamp" in entry, f"Entry {i} missing 'timestamp' field"
        assert "game_time_minutes" in entry, f"Entry {i} missing 'game_time_minutes' field"
        assert "state_snapshot" in entry, f"Entry {i} missing 'state_snapshot' field"
        assert "context_tags" in entry, f"Entry {i} missing 'context_tags' field"
        assert "reasoning" in entry, f"Entry {i} missing 'reasoning' field"
        assert "action" in entry, f"Entry {i} missing 'action' field"
        assert "execution_time_ms" in entry, f"Entry {i} missing 'execution_time_ms' field"

        # Verify state_snapshot has required fields
        snapshot = entry["state_snapshot"]
        assert "health" in snapshot
        assert "thirst" in snapshot
        assert "hunger" in snapshot
        assert "fatigue" in snapshot
        assert "morale" in snapshot
        assert "location" in snapshot
        assert "visible_items" in snapshot
        assert "visible_threats" in snapshot

    # Verify final summary was displayed
    captured = capsys.readouterr()
    assert "SESSION SUMMARY" in captured.out
    assert "Turns executed: 50" in captured.out
    assert "Average latency:" in captured.out
    assert "Log file:" in captured.out
    assert str(log_file) in captured.out

    # Verify mocked components were called expected number of times
    assert mock_components["ai_interface"].query_claude.call_count == 50
    assert mock_components["terminal"].send_keypress.call_count == 50
