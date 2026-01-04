from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.cddai.decision.decision_engine import DecisionEngine
from src.cddai.models.game_state import GameState


def build_state(turn: int = 0) -> GameState:
    return GameState(
        health=95,
        thirst="Thirsty",
        hunger="Hungry",
        fatigue="Tired",
        morale=2,
        location="Shelter",
        visible_items=["water"],
        visible_threats=["zombie"],
        world_time=turn * 10,
        turn_number=turn,
    )


@pytest.fixture
def mocked_engine_components():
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

    screen_capture.capture_screen.return_value = "Location: Shelter"
    screen_capture.strip_ansi_codes.return_value = "Location: Shelter"
    screen_parser.parse_state.return_value = {"location": "Shelter"}
    json_reader.read_save_file.return_value = {}

    state_sequence = [build_state(turn=i) for i in range(10)]
    state_composer.compose_state.side_effect = state_sequence

    context_analyzer.analyze_situation.return_value = ["general_survival"]
    knowledge_base.load_knowledge.return_value = "Knowledge text"
    ai_interface.query_claude.return_value = {"action": "e", "reasoning": "Check water"}
    terminal.send_keypress.return_value = True

    goal_manager.is_complete.side_effect = [False] * 9 + [True]
    decision_logger.start_session.return_value = None

    return dict(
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


def test_decision_engine_runs_ten_turns(mocked_engine_components) -> None:
    engine = DecisionEngine(**mocked_engine_components)
    engine.run_session("Survive 3 Days", max_turns=10)

    assert mocked_engine_components["goal_manager"].is_complete.call_count >= 10
    assert mocked_engine_components["ai_interface"].query_claude.call_count == 9
    assert mocked_engine_components["decision_logger"].log_decision.call_count == 9
