"""Rule-based analyzer for selecting knowledge tags based on game state."""

from __future__ import annotations

import logging
from typing import Dict, Iterable, List, Set, Tuple

from ..models.game_state import GameState

logger = logging.getLogger(__name__)


class ContextAnalyzer:
    """Determines relevant knowledge tags for the current situation."""

    MAX_TAGS = 8
    CRITICAL_THRESHOLD = 8
    IMPORTANT_THRESHOLD = 5
    USEFUL_THRESHOLD = 2
    FALLBACK_TAGS: Tuple[str, ...] = ("general_survival",)

    _TAG_CATEGORY_MAP = {
        "combat_tactics": "combat",
        "healing": "combat",
        "thirst_mechanics": "resource_management",
        "water_sources": "resource_management",
        "hunger_mechanics": "resource_management",
        "food_sources": "resource_management",
        "crafting": "crafting",
        "item_identification": "exploration",
        "general_survival": "exploration",
    }

    def __init__(self) -> None:
        self._last_categories: Set[str] = set()

    @property
    def last_categories(self) -> Set[str]:
        """Returns the context categories inferred during the last analysis."""
        return set(self._last_categories)

    def analyze_situation(self, state: GameState) -> List[str]:
        """
        Analyze the game state and return an ordered list of knowledge tags.

        The returned tags are limited to MAX_TAGS, prioritised by urgency
        (CRITICAL → IMPORTANT → USEFUL). When no specific urgency is detected,
        general survival knowledge is requested as a fallback.
        """
        if state is None:
            raise ValueError("state must be provided")

        urgency_scores = self._assess_urgency(state)
        logger.debug("Urgency scores: %s", urgency_scores)

        sorted_scores = sorted(
            urgency_scores.items(), key=lambda item: (item[1], item[0]), reverse=True
        )

        selected: List[str] = []
        for tag, score in sorted_scores:
            if len(selected) >= self.MAX_TAGS:
                break
            if score >= self.CRITICAL_THRESHOLD:
                selected.append(tag)
            elif score >= self.IMPORTANT_THRESHOLD:
                selected.append(tag)
            elif score >= self.USEFUL_THRESHOLD:
                selected.append(tag)

        if not selected:
            selected.extend(self.FALLBACK_TAGS)

        unique_tags = self._dedupe_preserve_order(selected)[: self.MAX_TAGS]
        self._last_categories = self._infer_categories(unique_tags)
        logger.debug("Selected categories: %s, tags: %s", self._last_categories, unique_tags)
        return unique_tags

    def _assess_urgency(self, state: GameState) -> Dict[str, int]:
        """
        Calculate urgency scores for available knowledge tags.

        Scores:
            8-10 → CRITICAL
            5-7  → IMPORTANT
            2-4  → USEFUL
        """
        urgency: Dict[str, int] = {}

        if state.ui_state:
            urgency["menu_navigation"] = 9

        health = state.health
        if health is not None:
            if health <= 0:
                urgency["combat_tactics"] = 10
                urgency["healing"] = 10
            elif health < 30:
                urgency["combat_tactics"] = max(urgency.get("combat_tactics", 0), 9)
                urgency["healing"] = max(urgency.get("healing", 0), 9)
            elif health < 60:
                urgency["healing"] = max(urgency.get("healing", 0), 5)

        thirst = (state.thirst or "").strip().lower()
        if thirst == "dehydrated":
            urgency["thirst_mechanics"] = 10
            urgency["water_sources"] = 10
        elif thirst == "very thirsty":
            urgency["thirst_mechanics"] = max(urgency.get("thirst_mechanics", 0), 7)
            urgency["water_sources"] = max(urgency.get("water_sources", 0), 7)
        elif thirst == "thirsty":
            urgency["thirst_mechanics"] = max(urgency.get("thirst_mechanics", 0), 4)

        hunger = (state.hunger or "").strip().lower()
        if hunger == "starving":
            urgency["hunger_mechanics"] = 10
            urgency["food_sources"] = 10
        elif hunger == "very hungry":
            urgency["hunger_mechanics"] = max(urgency.get("hunger_mechanics", 0), 7)
            urgency["food_sources"] = max(urgency.get("food_sources", 0), 7)
        elif hunger == "hungry":
            urgency["food_sources"] = max(urgency.get("food_sources", 0), 3)

        if state.visible_threats:
            urgency["combat_tactics"] = max(urgency.get("combat_tactics", 0), 9)

        if state.visible_items:
            urgency["item_identification"] = max(urgency.get("item_identification", 0), 3)

        if state.world_time and state.world_time > 480:
            urgency["crafting"] = max(urgency.get("crafting", 0), 3)

        return urgency

    def _infer_categories(self, tags: Iterable[str]) -> Set[str]:
        categories = {
            self._TAG_CATEGORY_MAP.get(tag, "resource_management") for tag in tags
        }
        return {category for category in categories if category}

    @staticmethod
    def _dedupe_preserve_order(items: Iterable[str]) -> List[str]:
        seen: Set[str] = set()
        ordered: List[str] = []
        for item in items:
            if item not in seen:
                seen.add(item)
                ordered.append(item)
        return ordered
