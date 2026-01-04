"""Demonstrate ContextAnalyzer + KnowledgeBase end-to-end usage."""

from __future__ import annotations

from pathlib import Path

from src.cddai.knowledge import ContextAnalyzer, KnowledgeBase
from src.cddai.models.game_state import GameState


def build_sample_state() -> GameState:
    return GameState(
        health=28,
        thirst="Very Thirsty",
        hunger="Hungry",
        fatigue="Tired",
        morale=0,
        location="forest edge",
        visible_items=["river"],
        visible_threats=["feral zombie"],
        inventory=[],
        skills={"survival": 2},
        world_time=520,
        turn_number=12345,
    )


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    knowledge_path = project_root / "data" / "knowledge_base"

    analyzer = ContextAnalyzer()
    knowledge_base = KnowledgeBase(knowledge_path)

    state = build_sample_state()
    tags = analyzer.analyze_situation(state)
    knowledge = knowledge_base.load_knowledge(tags)

    print("Selected tags:", tags)
    print("--- knowledge snippet ---")
    print(knowledge[:1000])


if __name__ == "__main__":
    main()
