"""JSONL decision logging for autonomous sessions."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

from cddai.models.game_state import GameState

logger = logging.getLogger(__name__)


class DecisionLogger:
    """Persist decisions and metadata for later analysis."""

    def __init__(self, log_dir: Path) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_session_file: Optional[Path] = None

    def start_session(self) -> None:
        """Create a new JSONL file for the upcoming session."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_session_file = self.log_dir / f"session_{timestamp}.jsonl"
        logger.info("Decision logging started: %s", self.current_session_file)

    def log_decision(
        self,
        turn: int,
        state: GameState,
        context_tags: Iterable[str],
        reasoning: str,
        action: str,
        execution_time_ms: int,
    ) -> None:
        """Append a structured record for the executed decision."""
        if not self.current_session_file:
            logger.error("Decision log attempted without active session")
            return

        payload = {
            "turn": turn,
            "timestamp": datetime.now().isoformat(),
            "execution_time_ms": execution_time_ms,
            "action": action,
            "reasoning": reasoning,
            "context_tags": list(context_tags or []),
            "game_time_minutes": state.world_time,
            "state_snapshot": {
                "health": state.health,
                "thirst": state.thirst,
                "hunger": state.hunger,
                "fatigue": state.fatigue,
                "morale": state.morale,
                "location": state.location,
                "visible_items": list(state.visible_items),
                "visible_threats": list(state.visible_threats),
            },
        }

        with self.current_session_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")

    def log_error(self, error_type: str, message: str) -> None:
        """Record an error condition along with the active log context."""
        logger.error("%s: %s", error_type, message)
        if not self.current_session_file:
            return

        payload = {
            "type": "error",
            "error_type": error_type,
            "message": message,
            "timestamp": datetime.now().isoformat(),
        }

        with self.current_session_file.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")
