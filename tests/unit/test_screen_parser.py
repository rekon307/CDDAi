from __future__ import annotations

import pytest

from cddai.perception.screen_parser import ScreenParser


def test_parse_state_extracts_sidebar_and_entities() -> None:
    sample_screen = (
        "\x1b[38;5;118mHead: 84/84\x1b[0m  Torso: 82/82  L Arm: 75/84  R Arm: 84/84  "
        "L Leg: 70/84  R Leg: 80/84\n"
        "Focus: 100  Morale: 2  Pain: 0\n"
        "Hunger: Peckish  Thirst: Slaked  Fatigue: Fresh\n"
        "Place: Evac Shelter (NW)\n"
        "You see here: pocket knife, bottled water, emergency jacket\n"
        "To the north you see a feral zombie!\n"
        "To the south you spot a giant spider skittering.\n"
        "Nearby: rock, stick\n"
    )

    parser = ScreenParser()
    result = parser.parse_state(sample_screen)

    assert result["health"] == 95  # Average of all body parts (rounded)
    assert result["thirst"] == "Slaked"
    assert result["hunger"] == "Peckish"
    assert result["fatigue"] == "Fresh"
    assert result["morale"] == 2
    assert result["location"] == "Evac Shelter (NW)"
    assert result["visible_items"] == [
        "pocket knife",
        "bottled water",
        "emergency jacket",
        "rock",
        "stick",
    ]
    assert result["visible_threats"] == ["feral zombie", "giant spider"]


def test_parse_state_handles_minimal_stats() -> None:
    sample_screen = "Head: 40/84\nHP: 60/100\nMorale: -4\n"

    parser = ScreenParser()
    result = parser.parse_state(sample_screen)

    assert result["health"] == 54  # Average of 40/84 (~48) and 60/100
    assert result["morale"] == -4
    assert result["thirst"] is None
    assert result["visible_items"] == []
    assert result["visible_threats"] == []


def test_parse_state_rejects_none_input() -> None:
    parser = ScreenParser()
    with pytest.raises(ValueError):
        parser.parse_state(None)  # type: ignore[arg-type]


def test_parse_state_handles_ascii_health_bars() -> None:
    sample_screen = (
        "Head  |||||  Torso  |||||  L Arm  |||||  R Arm  ||||.  L Leg  |||||  R Leg  |||||\n"
        "Focus 100  Morale 3  Pain 0\n"
        "Hunger Peckish  Thirst Slaked  Fatigue Fresh\n"
    )

    parser = ScreenParser()
    result = parser.parse_state(sample_screen)

    assert result["health"] == 97  # One limb slightly damaged
    assert result["hunger"] == "Peckish"
    assert result["thirst"] == "Slaked"
    assert result["fatigue"] == "Fresh"
    assert result["morale"] == 3


def test_parse_state_normalizes_graphical_status_bars() -> None:
    sample_screen = (
        "Head |||||  Torso |||||\n"
        "Thirst (0X(B####....(0X(B  Hunger ....+++..\n"
        "Fatigue ###.....\n"
    )

    parser = ScreenParser()
    result = parser.parse_state(sample_screen)

    assert result["thirst"].startswith("50%")
    assert result["hunger"].startswith("33%")
    assert result["fatigue"].startswith("38%")  # 3 filled / 8 total


def test_parse_state_detects_main_menu_ui_state() -> None:
    sample_screen = (
        "MAIN MENU\n"
        "0 View help\n"
        "1 Display keybindings menu\n"
        "S Save and quit\n"
    )

    parser = ScreenParser()
    result = parser.parse_state(sample_screen)

    assert result["ui_state"] == "main_menu"
    assert result["ui_title"] == "Main Menu"
    assert result["ui_options"][:3] == [
        "0 View help",
        "1 Display keybindings menu",
        "S Save and quit",
    ]
