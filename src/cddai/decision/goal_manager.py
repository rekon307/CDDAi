"""Goal tracking utilities for the decision engine."""

from __future__ import annotations

import logging
from typing import Iterable

from cddai.models.game_state import GameState

logger = logging.getLogger(__name__)


class GoalManager:
    """Tracks high-level goals, progress, and completion status."""

    SURVIVAL_MINUTES = 3 * 24 * 60  # survive 3 days (4320 minutes)

    def __init__(self) -> None:
        self._goal: str = ""
        self._start_world_time: int | None = None

    def set_goal(self, goal_description: str) -> None:
        """Store canonical goal description for later checks."""
        self._goal = (goal_description or "").strip().lower()
        self._start_world_time = None
        logger.info("Goal set to '%s'", goal_description)

    def is_complete(self, state: GameState) -> bool:
        """Return True when the active goal succeeds."""
        if state is None:
            raise ValueError("state must be provided")

        self._initialise_start_time(state)

        if "survive 3 days" in self._goal:
            start_time = self._start_world_time if self._start_world_time is not None else state.world_time
            elapsed = state.world_time - start_time
            return elapsed >= self.SURVIVAL_MINUTES

        if "find vehicle" in self._goal:
            return self._contains_keyword(state.visible_items, "vehicle")

        logger.warning("Goal '%s' not recognised; treating as incomplete", self._goal)
        return False

    def get_progress(self, state: GameState) -> str:
        """Return descriptive progress text for the active goal."""
        if state is None:
            raise ValueError("state must be provided")

        self._initialise_start_time(state)

        if "survive 3 days" in self._goal:
            start_time = self._start_world_time if self._start_world_time is not None else state.world_time
            elapsed = state.world_time - start_time
            days_elapsed = elapsed / (24 * 60)
            target_days = 3.0
            percent = min(100.0, (days_elapsed / target_days) * 100 if target_days else 0.0)
            return f"Day {days_elapsed:.2f} / {target_days:.2f} ({percent:.0f}% complete)"

        if "find vehicle" in self._goal:
            found = self._contains_keyword(state.visible_items, "vehicle")
            return "Vehicle located" if found else "Searching for vehicle"

        return "Goal progress unavailable"

    def _initialise_start_time(self, state: GameState) -> None:
        if self._start_world_time is None:
            self._start_world_time = state.world_time or 0

    @staticmethod
    def _contains_keyword(items: Iterable[str], keyword: str) -> bool:
        for item in items or []:
            if keyword.lower() in str(item).lower():
                return True
        return False
