"""Game state datamodel for CDDAi perception layer."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List


@dataclass(slots=True)  # Memory optimization for high-frequency instantiation
class GameState:
    """Complete snapshot of Cataclysm: DDA game state at a single moment."""

    health: int | None
    thirst: str | None
    hunger: str | None
    fatigue: str | None
    morale: int | None
    location: str | None
    ui_state: str | None = None
    ui_title: str | None = None
    ui_options: List[str] = field(default_factory=list)
    visible_items: List[str] = field(default_factory=list)
    visible_threats: List[str] = field(default_factory=list)
    inventory: List[Dict[str, Any]] = field(default_factory=list)
    skills: Dict[str, int] = field(default_factory=dict)
    world_time: int = 0
    turn_number: int = 0
    timestamp: datetime = field(default_factory=lambda: datetime.now())
    consistency_score: float = 1.0
