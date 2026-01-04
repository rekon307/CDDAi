from __future__ import annotations

import time
from pathlib import Path

import pytest

from src.cddai.knowledge.knowledge_base import KnowledgeBase

PROJECT_ROOT = Path(__file__).resolve().parents[2]
KB_PATH = PROJECT_ROOT / "data" / "knowledge_base"


@pytest.fixture
def knowledge_base() -> KnowledgeBase:
    return KnowledgeBase(KB_PATH)


def test_baseline_always_included(knowledge_base: KnowledgeBase) -> None:
    content = knowledge_base.load_knowledge(["combat_tactics"])

    assert "KEYBINDINGS:" in content
    assert "BASIC SURVIVAL:" in content
    assert "combat tactics" in content.lower()


def test_tag_mapping_loads_expected_files(knowledge_base: KnowledgeBase) -> None:
    content = knowledge_base.load_knowledge(["thirst_mechanics"])

    assert "THIRST_SYSTEM" in content


def test_caching_skips_repeated_file_reads(knowledge_base: KnowledgeBase, monkeypatch: pytest.MonkeyPatch) -> None:
    tags = ["thirst_mechanics", "water_sources"]
    knowledge_base.load_knowledge(tags)

    def fail(*args, **kwargs):  # pragma: no cover - executed only on cache miss
        raise AssertionError("Cache miss after priming")

    monkeypatch.setattr(knowledge_base, "_load_knowledge_for_tag", fail)

    content = knowledge_base.load_knowledge(tags)

    assert isinstance(content, str) and content


def test_format_json_produces_readable_text(knowledge_base: KnowledgeBase) -> None:
    sample = {
        "topic": "sample_topic",
        "summary": "Summary text",
        "details": {
            "steps": ["one", "two"],
            "stats": {"speed": 100, "damage": 15},
        },
    }

    formatted = knowledge_base._format_json_knowledge(sample)

    assert "SAMPLE_TOPIC" in formatted
    assert "Steps" in formatted
    assert "Stats" in formatted


def test_missing_tag_returns_baseline_only(knowledge_base: KnowledgeBase) -> None:
    content = knowledge_base.load_knowledge(["unknown_tag"])

    assert "KEYBINDINGS:" in content
    assert "unknown_tag" not in content


def test_get_keybinding_returns_action_key(knowledge_base: KnowledgeBase) -> None:
    key = knowledge_base.get_keybinding("craft")

    assert key


def test_performance_under_one_second(knowledge_base: KnowledgeBase) -> None:
    tags = [
        "thirst_mechanics",
        "water_sources",
        "combat_tactics",
        "food_sources",
        "crafting",
        "item_identification",
        "hunger_mechanics",
        "healing",
    ]

    start = time.perf_counter()
    content = knowledge_base.load_knowledge(tags)
    duration = time.perf_counter() - start

    assert duration < 1.0
    assert "HEALTH_SYSTEM" in content
    assert "EARLY_GAME_CRAFTING" in content


def test_fallback_returns_general_survival(knowledge_base: KnowledgeBase) -> None:
    content = knowledge_base.load_knowledge([])

    assert "EARLY GAME STRATEGY" in content.upper()
