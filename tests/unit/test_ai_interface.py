from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict
from unittest.mock import MagicMock, patch

import pytest

from src.cddai.decision.ai_interface import AIInterface
from src.cddai.knowledge.knowledge_base import KnowledgeBase
from src.cddai.models.game_state import GameState


def build_state(**overrides: Dict[str, object]) -> GameState:
    base = dict(
        health=90,
        thirst="Thirsty",
        hunger="Peckish",
        fatigue="Tired",
        morale=5,
        location="Makeshift shelter",
        visible_items=["water bottle", "knife"],
        visible_threats=["zombie"],
        world_time=120,
        turn_number=42,
    )
    base.update(overrides)
    return GameState(**base)


@pytest.fixture
def ai_interface() -> AIInterface:
    return AIInterface(timeout_seconds=1, max_retries=3)


@pytest.fixture
def knowledge_base() -> KnowledgeBase:
    return KnowledgeBase(Path("data/knowledge_base"))


def test_build_prompt_includes_required_sections(ai_interface: AIInterface) -> None:
    state = build_state()
    prompt = ai_interface._build_prompt(state, "Knowledge text", "Survive")

    assert "GOAL:" in prompt
    assert "STATE:" in prompt
    assert "KNOWLEDGE:" in prompt
    assert "INSTRUCTION:" in prompt
    assert "- Health: 90" in prompt
    assert "- World Time: 0d 02h 00m" in prompt


def test_build_prompt_formats_collections(ai_interface: AIInterface) -> None:
    state = build_state(visible_items=["rope"], visible_threats=[])
    prompt = ai_interface._build_prompt(state, "", "Escape town")

    assert "- Nearby Items: rope" in prompt
    assert "- Nearby Threats: None" in prompt


def test_call_claude_cli_invokes_subprocess(ai_interface: AIInterface) -> None:
    completed_process = MagicMock()
    completed_process.returncode = 0
    completed_process.stdout = '{"action": "e"}'
    with patch("src.cddai.decision.ai_interface.subprocess.run", return_value=completed_process) as mocked_run:
        result = ai_interface._call_claude_cli("prompt")

    mocked_run.assert_called_once()
    assert result == '{"action": "e"}'


def test_parse_response_plain_json(ai_interface: AIInterface) -> None:
    parsed = ai_interface._parse_response('{"action": "e", "reasoning": "Check items"}')

    assert parsed["action"] == "e"
    assert parsed["reasoning"] == "Check items"


def test_parse_response_markdown_wrapped_json(ai_interface: AIInterface) -> None:
    payload = "```json\n{\"action\": \"G\", \"reasoning\": \"Grab water\"}\n```"
    parsed = ai_interface._parse_response(payload)

    assert parsed["action"] == "G"
    assert parsed["reasoning"] == "Grab water"


def test_parse_response_invalid_json_raises(ai_interface: AIInterface) -> None:
    with pytest.raises(ValueError, match="not valid JSON"):
        ai_interface._parse_response("not json")


def test_parse_response_missing_action_raises(ai_interface: AIInterface) -> None:
    with pytest.raises(ValueError, match="missing required 'action'"):
        ai_interface._parse_response('{"reasoning": "nothing"}')


def test_validate_action_accepts_known_key(
    ai_interface: AIInterface, knowledge_base: KnowledgeBase
) -> None:
    assert ai_interface.validate_action("e", knowledge_base) is True


def test_validate_action_rejects_unknown_key(
    ai_interface: AIInterface, knowledge_base: KnowledgeBase
) -> None:
    assert ai_interface.validate_action("???", knowledge_base) is False


def test_query_claude_retries_then_succeeds(
    ai_interface: AIInterface, knowledge_base: KnowledgeBase
) -> None:
    responses = [
        subprocess.TimeoutExpired(cmd="claude", timeout=1),
        '{"action": "e", "reasoning": "Check water"}',
    ]

    with (
        patch("src.cddai.decision.ai_interface.time.sleep") as mocked_sleep,
        patch(
            "src.cddai.decision.ai_interface.AIInterface._call_claude_cli",
            side_effect=responses,
        ),
    ):
        decision = ai_interface.query_claude(
            build_state(), "knowledge", "goal", knowledge_base=knowledge_base
        )

    assert decision["action"] == "e"
    mocked_sleep.assert_called_once_with(1)


def test_query_claude_raises_after_max_retries(
    ai_interface: AIInterface, knowledge_base: KnowledgeBase
) -> None:
    error = subprocess.TimeoutExpired(cmd="claude", timeout=1)
    with (
        patch("src.cddai.decision.ai_interface.time.sleep") as mocked_sleep,
        patch(
            "src.cddai.decision.ai_interface.AIInterface._call_claude_cli",
            side_effect=[error, error, error],
        ),
    ):
        with pytest.raises(RuntimeError, match="failed after"):
            ai_interface.query_claude(
                build_state(), "knowledge", "goal", knowledge_base=knowledge_base
            )

    assert mocked_sleep.call_count == 2
