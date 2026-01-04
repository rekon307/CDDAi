"""Hybrid state composer merges ASCII and JSON data into a unified GameState."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Dict, List

from ..models import GameState

logger = logging.getLogger(__name__)


class StateComposer:
    """Merges ScreenParser and JSONReader outputs into a GameState."""

    def compose_state(
        self,
        ascii_data: Dict[str, Any],
        json_data: Dict[str, Any],
        turn_number: int,
    ) -> GameState:
        """Create unified GameState with validation and consistency scoring."""
        ascii_health = self._normalize_ascii_value(ascii_data.get("health"))
        json_health = json_data.get("health")
        health = self._merge_field(ascii_health, json_health, "health")

        ascii_morale = self._normalize_ascii_value(ascii_data.get("morale"))
        json_morale = json_data.get("morale")
        morale = self._merge_field(ascii_morale, json_morale, "morale")

        thirst = self._prefer_ascii(ascii_data.get("thirst"), json_data.get("thirst"))
        hunger = self._prefer_ascii(ascii_data.get("hunger"), json_data.get("hunger"))
        fatigue = self._prefer_ascii(ascii_data.get("fatigue"), json_data.get("fatigue"))
        location = self._prefer_ascii(ascii_data.get("location"), json_data.get("location"))

        visible_items = self._as_list(ascii_data.get("visible_items"))
        visible_threats = self._as_list(ascii_data.get("visible_threats"))
        inventory = self._as_list(json_data.get("inventory"))
        skills = self._as_dict(json_data.get("skills"))
        world_time = self._as_int(json_data.get("world_time"))
        ui_title = ascii_data.get("ui_title")
        ui_options = self._as_str_list(ascii_data.get("ui_options"))

        consistency_score = self._calculate_consistency(ascii_data, json_data)

        state = GameState(
            health=health,
            thirst=thirst,
            hunger=hunger,
            fatigue=fatigue,
            morale=morale,
            location=location,
            ui_state=ascii_data.get("ui_state"),
            ui_title=ui_title,
            ui_options=ui_options,
            visible_items=visible_items,
            visible_threats=visible_threats,
            inventory=inventory,
            skills=skills,
            world_time=world_time,
            turn_number=turn_number,
            timestamp=datetime.now(),
            consistency_score=consistency_score,
        )

        logger.debug(
            "State composed for turn %s with consistency %.2f",
            turn_number,
            consistency_score,
        )
        return state

    def _merge_field(self, ascii_val: Any, json_val: Any, field_name: str) -> Any:
        """Merge a single field, preferring ASCII while validating numeric deltas."""
        if ascii_val is None:
            return json_val

        if json_val is None:
            return ascii_val

        if isinstance(ascii_val, (int, float)) and isinstance(json_val, (int, float)):
            diff = abs(ascii_val - json_val)
            if diff > 5:
                logger.warning(
                    "ASCII/JSON mismatch for %s: ASCII=%s JSON=%s (diff=%s)",
                    field_name,
                    ascii_val,
                    json_val,
                    diff,
                )

        return ascii_val

    def _calculate_consistency(
        self,
        ascii_data: Dict[str, Any],
        json_data: Dict[str, Any],
    ) -> float:
        """Compute consistency score by comparing shared numeric fields."""
        comparable_fields = ("health", "morale")
        matches = 0
        total = 0

        for field in comparable_fields:
            ascii_val = self._normalize_ascii_value(ascii_data.get(field))
            json_val = json_data.get(field)

            if ascii_val is None or json_val is None:
                continue

            total += 1

            if isinstance(ascii_val, (int, float)) and isinstance(json_val, (int, float)):
                if abs(ascii_val - json_val) <= 5:
                    matches += 1
            elif ascii_val == json_val:
                matches += 1

        if total == 0:
            return 1.0

        return matches / total

    @staticmethod
    def _normalize_ascii_value(value: Any) -> Any:
        """Treat placeholder ASCII values like '???' as missing."""
        if isinstance(value, str) and value.strip() == "???":
            return None
        return value

    @staticmethod
    def _prefer_ascii(ascii_val: Any, json_val: Any) -> Any:
        """Prefer ASCII value unless it is missing or ambiguous."""
        normalized = StateComposer._normalize_ascii_value(ascii_val)
        return normalized if normalized is not None else json_val

    @staticmethod
    def _as_list(value: Any) -> List[Any]:
        """Return a copy of list-like value, defaulting to empty list."""
        if isinstance(value, list):
            return list(value)
        if value is None:
            return []
        return [value]

    @staticmethod
    def _as_dict(value: Any) -> Dict[str, Any]:
        """Ensure dictionary output for mapping fields."""
        if isinstance(value, dict):
            return dict(value)
        return {}

    @staticmethod
    def _as_int(value: Any) -> int:
        """Convert JSON numeric fields to integers with graceful fallback."""
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                return 0
        return 0

    @staticmethod
    def _as_str_list(value: Any) -> List[str]:
        """Normalise option lists into strings."""
        if isinstance(value, list):
            return [str(item) for item in value if item is not None]
        if value is None:
            return []
        return [str(value)]
