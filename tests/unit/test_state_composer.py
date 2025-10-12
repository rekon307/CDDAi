from datetime import datetime
from typing import Any, Dict

import pytest

from cddai.models import GameState
from cddai.perception import StateComposer


@pytest.fixture
def composer() -> StateComposer:
    return StateComposer()


@pytest.fixture
def ascii_data() -> Dict[str, Any]:
    return {
        "health": 95,
        "thirst": "Quenched",
        "hunger": "Satisfied",
        "fatigue": "Fresh",
        "morale": 80,
        "location": "Shelter",
        "visible_items": ["pistol", "bandage"],
        "visible_threats": ["zombie"],
    }


@pytest.fixture
def json_data() -> Dict[str, Any]:
    return {
        "health": 92,
        "morale": 78,
        "inventory": [{"id": "bandage", "charges": 1}],
        "skills": {"survival": 2},
        "world_time": 123,
    }


def test_compose_state_with_complete_inputs(
    composer: StateComposer, ascii_data: Dict[str, Any], json_data: Dict[str, Any]
) -> None:
    state = composer.compose_state(ascii_data, json_data, turn_number=42)

    assert isinstance(state, GameState)
    assert state.health == 95  # prefers ASCII
    assert state.thirst == "Quenched"
    assert state.inventory == json_data["inventory"]
    assert state.skills == json_data["skills"]
    assert state.world_time == 123
    assert state.turn_number == 42
    assert isinstance(state.timestamp, datetime)
    assert state.consistency_score == pytest.approx(1.0, rel=1e-3)


def test_compose_state_uses_json_when_ascii_missing_health(
    composer: StateComposer, ascii_data: Dict[str, Any], json_data: Dict[str, Any]
) -> None:
    ascii_data = {**ascii_data, "health": None}

    state = composer.compose_state(ascii_data, json_data, turn_number=1)

    assert state.health == json_data["health"]


def test_compose_state_handles_unknown_ascii_value(
    composer: StateComposer, ascii_data: Dict[str, Any], json_data: Dict[str, Any]
) -> None:
    ascii_data = {**ascii_data, "health": "???"}

    state = composer.compose_state(ascii_data, json_data, turn_number=1)

    assert state.health == json_data["health"]


def test_compose_state_handles_missing_json_details(
    composer: StateComposer, ascii_data: Dict[str, Any]
) -> None:
    json_data: Dict[str, Any] = {
        "health": None,
        "morale": None,
        "inventory": None,
        "skills": None,
        "world_time": None,
    }

    state = composer.compose_state(ascii_data, json_data, turn_number=7)

    assert state.inventory == []
    assert state.skills == {}
    assert state.world_time == 0
    assert state.morale == ascii_data["morale"]


def test_numeric_mismatch_logs_warning(
    composer: StateComposer, ascii_data: Dict[str, Any], json_data: Dict[str, Any], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level("WARNING")
    json_data = {**json_data, "health": 10}

    composer.compose_state(ascii_data, json_data, turn_number=9)

    messages = [record.message for record in caplog.records if record.levelname == "WARNING"]
    assert any("mismatch" in message for message in messages)


def test_consistency_score_reflects_mismatches(
    composer: StateComposer, ascii_data: Dict[str, Any], json_data: Dict[str, Any]
) -> None:
    ascii_data = {**ascii_data, "morale": 10}
    json_data = {**json_data, "health": 50, "morale": 80}

    state = composer.compose_state(ascii_data, json_data, turn_number=3)

    assert state.consistency_score == pytest.approx(0.0, abs=1e-3)


def test_merge_field_prefers_ascii_with_fallback(composer: StateComposer) -> None:
    assert composer._merge_field(None, 10, "health") == 10
    assert composer._merge_field(15, None, "health") == 15


def test_normalize_ascii_value_handles_unknown_placeholder(composer: StateComposer) -> None:
    assert composer._normalize_ascii_value("???") is None
    assert composer._normalize_ascii_value("  ???  ") is None


def test_normalize_ascii_value_preserves_valid_values(composer: StateComposer) -> None:
    assert composer._normalize_ascii_value("") == ""
    assert composer._normalize_ascii_value("Healthy") == "Healthy"
    assert composer._normalize_ascii_value(100) == 100
    assert composer._normalize_ascii_value(None) is None
