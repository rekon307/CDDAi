from __future__ import annotations

import pytest

from src.cddai.decision.goal_manager import GoalManager
from src.cddai.models.game_state import GameState


def build_state(**overrides) -> GameState:
    base = dict(
        health=100,
        thirst="Thirsty",
        hunger="Hungry",
        fatigue="Rested",
        morale=10,
        location="Shelter",
        visible_items=["Vehicle frame"],
        visible_threats=["zombie"],
        world_time=0,
        turn_number=0,
    )
    base.update(overrides)
    return GameState(**base)


def test_goal_manager_survive_three_days_completion() -> None:
    manager = GoalManager()
    manager.set_goal("Survive 3 Days")

    initial_state = build_state(world_time=0)
    assert manager.is_complete(initial_state) is False

    later_state = build_state(world_time=GoalManager.SURVIVAL_MINUTES + 10)
    assert manager.is_complete(later_state) is True


def test_goal_manager_progress_text() -> None:
    manager = GoalManager()
    manager.set_goal("Survive 3 Days")

    state = build_state(world_time=60)  # 1 hour
    progress = manager.get_progress(state)

    assert "Day" in progress
    assert "%" in progress


def test_goal_manager_vehicle_goal_detects_item() -> None:
    manager = GoalManager()
    manager.set_goal("Find Vehicle")

    state = build_state(visible_items=["Vehicle frame"])
    assert manager.is_complete(state) is True
    assert manager.get_progress(state) == "Vehicle located"


def test_goal_manager_unknown_goal_warns(caplog: pytest.LogCaptureFixture) -> None:
    manager = GoalManager()
    manager.set_goal("Unknown Goal")

    state = build_state()
    with caplog.at_level("WARNING"):
        assert manager.is_complete(state) is False
    assert "not recognised" in caplog.text
