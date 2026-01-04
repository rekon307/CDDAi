from __future__ import annotations

import pytest

from src.cddai.knowledge.context_analyzer import ContextAnalyzer
from src.cddai.models.game_state import GameState


@pytest.fixture
def analyzer() -> ContextAnalyzer:
    return ContextAnalyzer()


def build_state(**overrides) -> GameState:
    base = dict(
        health=100,
        thirst=None,
        hunger=None,
        fatigue=None,
        morale=None,
        location="shelter",
        ui_state=None,
        ui_title=None,
        ui_options=[],
        visible_items=[],
        visible_threats=[],
        inventory=[],
        skills={},
        world_time=0,
        turn_number=0,
    )
    base.update(overrides)
    return GameState(**base)


def test_critical_thirst_prioritises_water_tags(analyzer: ContextAnalyzer) -> None:
    state = build_state(thirst="Dehydrated")

    tags = analyzer.analyze_situation(state)

    assert "thirst_mechanics" in tags
    assert "water_sources" in tags
    assert tags.index("thirst_mechanics") < 3
    assert tags.index("water_sources") < 3


def test_low_health_promotes_combat_and_healing(analyzer: ContextAnalyzer) -> None:
    state = build_state(health=25)

    tags = analyzer.analyze_situation(state)

    assert "combat_tactics" in tags
    assert "healing" in tags
    assert tags.index("combat_tactics") < 3
    assert tags.index("healing") < 3


def test_visible_threats_mark_combat_critical(analyzer: ContextAnalyzer) -> None:
    state = build_state(visible_threats=["zombie"])

    tags = analyzer.analyze_situation(state)

    assert tags[0] == "combat_tactics"


def test_healthy_state_uses_fallback(analyzer: ContextAnalyzer) -> None:
    state = build_state()

    tags = analyzer.analyze_situation(state)

    assert tags == ["general_survival"]


def test_inventory_menu_promotes_menu_navigation(analyzer: ContextAnalyzer) -> None:
    state = build_state(ui_state="inventory_organization")

    tags = analyzer.analyze_situation(state)

    assert tags[0] == "menu_navigation"


def test_multiple_urgencies_respect_priority(analyzer: ContextAnalyzer) -> None:
    state = build_state(
        health=20,
        thirst="Very Thirsty",
        hunger="Very Hungry",
        visible_threats=["zombie"],
        visible_items=["water"],
        world_time=600,
    )

    tags = analyzer.analyze_situation(state)

    assert tags[0] in {"thirst_mechanics", "water_sources", "combat_tactics", "healing"}
    assert "crafting" in tags
    assert "item_identification" in tags
    assert len(tags) <= analyzer.MAX_TAGS


def test_tag_limit_enforced(analyzer: ContextAnalyzer) -> None:
    state = build_state(
        health=10,
        thirst="Dehydrated",
        hunger="Starving",
        visible_threats=["zombie", "wolf"],
        visible_items=["axe", "rope"],
        world_time=900,
    )

    tags = analyzer.analyze_situation(state)

    assert len(tags) <= analyzer.MAX_TAGS


def test_assess_urgency_handles_zero_and_none(analyzer: ContextAnalyzer) -> None:
    zero_state = build_state(health=0, thirst=None, hunger=None)
    urgencies = analyzer._assess_urgency(zero_state)
    assert urgencies["healing"] == 10
    assert urgencies["combat_tactics"] == 10

    none_state = build_state(health=None, thirst=None, hunger=None)
    urgencies_none = analyzer._assess_urgency(none_state)
    assert urgencies_none == {}
