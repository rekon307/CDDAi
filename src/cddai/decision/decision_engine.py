"""Decision engine orchestrating the autonomous gameplay loop."""

from __future__ import annotations

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, TYPE_CHECKING

from cddai.models.game_state import GameState

if TYPE_CHECKING:  # pragma: no cover - typing aids only
    from cddai.decision.ai_interface import AIInterface
    from cddai.decision.goal_manager import GoalManager
    from cddai.execution.terminal_controller import TerminalController
    from cddai.knowledge.context_analyzer import ContextAnalyzer
    from cddai.knowledge.knowledge_base import KnowledgeBase
    from cddai.logging.decision_logger import DecisionLogger
    from cddai.perception.json_reader import JSONReader
    from cddai.perception.screen_capture import ScreenCapture
    from cddai.perception.screen_parser import ScreenParser
    from cddai.perception.state_composer import StateComposer

logger = logging.getLogger(__name__)


class DecisionEngine:
    """Coordinate perception, knowledge, AI, and execution layers."""

    def __init__(
        self,
        terminal: "TerminalController",
        screen_capture: "ScreenCapture",
        screen_parser: "ScreenParser",
        json_reader: "JSONReader",
        state_composer: "StateComposer",
        knowledge_base: "KnowledgeBase",
        context_analyzer: "ContextAnalyzer",
        ai_interface: "AIInterface",
        goal_manager: "GoalManager",
        decision_logger: "DecisionLogger",
    ) -> None:
        self.terminal = terminal
        self.screen_capture = screen_capture
        self.screen_parser = screen_parser
        self.json_reader = json_reader
        self.state_composer = state_composer
        self.knowledge_base = knowledge_base
        self.context_analyzer = context_analyzer
        self.ai_interface = ai_interface
        self.goal_manager = goal_manager
        self.decision_logger = decision_logger

        self.turn: int = 0
        self._latency_samples: List[int] = []
        self._current_ui_state: Optional[str] = None
        self._ui_state_streak: int = 0
        self._screen_dump_dir: Optional[Path] = None
        self._ui_override_counts: Dict[str, int] = {}

    def run_session(self, goal: str, max_turns: int = 1000) -> None:
        """
        Execute the decision loop until the goal is achieved or max turns reached.

        Flow:
            1. Acquire state from perception pipeline
            2. Analyze context and load knowledge
            3. Query AIInterface for next action
            4. Execute action via TerminalController
            5. Log decision and display progress
        """
        logger.info("Starting decision session: goal=%s, max_turns=%s", goal, max_turns)
        self.turn = 0
        self._latency_samples.clear()
        self.decision_logger.start_session()
        self.goal_manager.set_goal(goal)
        self._screen_dump_dir = Path("logs") / f"screen_dump_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self._screen_dump_dir.mkdir(parents=True, exist_ok=True)

        state: Optional[GameState] = None

        try:
            while self.turn < max_turns:
                turn_start = time.perf_counter()

                state = self.get_current_state()
                self._update_ui_state_tracker(state.ui_state)
                if self.goal_manager.is_complete(state):
                    logger.info("Goal achieved after %d turns", self.turn)
                    break

                context_tags = self.context_analyzer.analyze_situation(state)
                knowledge = self.knowledge_base.load_knowledge(context_tags)
                decision = self._maybe_override_ui(state)
                if decision is None:
                    decision = self.ai_interface.query_claude(
                        state,
                        knowledge,
                        goal,
                        knowledge_base=self.knowledge_base,
                    )

                action = decision.get("action", "")
                executed = self.execute_action(action)

                latency_ms = int((time.perf_counter() - turn_start) * 1000)
                self._latency_samples.append(latency_ms)

                # Warn on individual spike latency
                if latency_ms > 5000:
                    logger.warning("Decision latency exceeded threshold: %sms", latency_ms)

                # Enforce average latency SLA per AC9/NFR002 (Story 2.3 Task 6)
                # Check after collecting at least 3 samples to avoid false alarms
                if len(self._latency_samples) >= 3:
                    avg_latency = sum(self._latency_samples) / len(self._latency_samples)
                    if avg_latency > 5000:
                        logger.error(
                            "LATENCY SLA VIOLATION: Average latency %.1fms exceeds 5s threshold (NFR002)",
                            avg_latency,
                        )
                        self.decision_logger.log_error(
                            "latency_sla_violation",
                            f"Average latency {avg_latency:.1f}ms exceeds 5000ms threshold after {len(self._latency_samples)} turns",
                        )

                self.decision_logger.log_decision(
                    turn=self.turn,
                    state=state,
                    context_tags=context_tags,
                    reasoning=decision.get("reasoning", ""),
                    action=action,
                    execution_time_ms=latency_ms,
                )

                self._display_progress(
                    state,
                    decision,
                    latency_ms,
                    executed=executed,
                )

                self.turn += 1
            else:
                logger.info("Maximum turns reached without completing goal")

        except KeyboardInterrupt:
            logger.info("Decision session interrupted by user")
        except Exception as exc:  # noqa: BLE001 - propagate unexpected failures
            logger.error("Decision session failed: %s", exc, exc_info=True)
            try:
                self.decision_logger.log_error("decision_engine_failure", str(exc))
            except Exception:  # noqa: BLE001 - logging should not mask original error
                logger.debug("Failed to log error via decision_logger", exc_info=True)
            raise
        finally:
            if state is not None:
                self._display_summary(state)
            else:
                logger.info("Decision session ended without capturing state")

    def get_current_state(self) -> GameState:
        """Capture terminal output, parse, and compose a GameState."""
        raw_screen = self.screen_capture.capture_screen()
        clean_screen = self.screen_capture.strip_ansi_codes(raw_screen)
        self._dump_screen(raw_screen, clean_screen)
        ascii_data = self.screen_parser.parse_state(clean_screen)
        json_data = self.json_reader.read_save_file()

        state = self.state_composer.compose_state(ascii_data, json_data, self.turn)
        logger.debug("Composed state for turn %d", self.turn)
        return state

    def execute_action(self, action: str) -> bool:
        """Send the chosen action to the terminal controller."""
        if not action:
            logger.warning("No action provided by AIInterface; skipping execution")
            return False

        success = self.terminal.send_keypress(action)
        if not success:
            logger.warning("Terminal rejected action: %s", action)
        return success

    def _display_progress(
        self,
        state: GameState,
        decision: Dict[str, str],
        latency_ms: int,
        executed: bool,
    ) -> None:
        """Print human-friendly progress for the current turn."""
        timestamp = state.timestamp.strftime("%H:%M:%S")
        progress = self.goal_manager.get_progress(state)
        status = "EXECUTED" if executed else "SKIPPED"

        logger.info(
            "[Turn %03d] [%s] [Action: %s] (%s) %s",
            state.turn_number,
            timestamp,
            decision.get("action", "?"),
            status,
            decision.get("reasoning", "No reasoning provided."),
        )
        logger.info(
            "  ├─ State: Health %s | Thirst %s | Hunger %s | Location %s | UI %s",
            state.health,
            state.thirst,
            state.hunger,
            state.location,
            state.ui_state or "Normal",
        )
        if state.ui_state:
            detail = state.ui_title or ""
            if detail:
                logger.info("  │   UI Title: %s", detail)
            if state.ui_options:
                preview = "; ".join(state.ui_options[:6])
                logger.info("  │   Options: %s%s", preview, " ..." if len(state.ui_options) > 6 else "")
        logger.info("  ├─ Latency: %d ms", latency_ms)
        logger.info("  └─ Progress: %s", progress)

    def _display_summary(self, final_state: GameState) -> None:
        """Show session summary including latency statistics and log location."""
        average_latency = (
            sum(self._latency_samples) / len(self._latency_samples)
            if self._latency_samples
            else 0.0
        )

        logger.info("%s", "=" * 60)
        logger.info("SESSION SUMMARY")
        logger.info("%s", "=" * 60)
        logger.info("Turns executed: %d", self.turn)
        logger.info("Average latency: %.1f ms", average_latency)
        logger.info(
            "Final state: Health %s, Thirst %s, Hunger %s, Location %s",
            final_state.health,
            final_state.thirst,
            final_state.hunger,
            final_state.location,
        )
        logger.info(
            "Goal progress: %s",
            self.goal_manager.get_progress(final_state),
        )
        log_file = getattr(self.decision_logger, "current_session_file", None)
        if log_file:
            logger.info("Log file: %s", log_file)

    def _update_ui_state_tracker(self, ui_state: Optional[str]) -> None:
        """Track consecutive occurrences of special UI states for fallback handling."""
        if ui_state:
            if ui_state != self._current_ui_state:
                self._current_ui_state = ui_state
                self._ui_state_streak = 1
                self._ui_override_counts = {ui_state: 0}
            else:
                self._ui_state_streak += 1
        else:
            self._current_ui_state = None
            self._ui_state_streak = 0
            self._ui_override_counts.clear()

    def _maybe_override_ui(self, state: GameState) -> Optional[Dict[str, str]]:
        """
        Provide automatic actions for stubborn UI states the AI struggles with.

        After repeated failed attempts, exit or confirm dialogs to keep progress moving.
        """
        if not state.ui_state:
            return None

        fallback_sequences = {
            "inventory_organization": ["Esc", "Esc", "Esc", "1", "RETURN", "Esc"],
            "pickup_menu": ["1", "RETURN", "Esc"],
            "advanced_inventory": ["Esc", "Esc", "Esc"],
            "confirmation_dialog": ["RETURN", "Esc"],
            "item_description": ["Esc", "Esc"],
            "generic_menu": ["RETURN", "Esc", "Esc"],
            "main_menu": ["Esc", "0", "q"],
        }

        sequence = fallback_sequences.get(state.ui_state)
        if sequence:
            counter = self._ui_override_counts.get(state.ui_state, 0)
            if counter < len(sequence):
                action = sequence[counter]
                self._ui_override_counts[state.ui_state] = counter + 1
                logger.warning(
                    "UI override for state '%s' attempt %d → %s",
                    state.ui_state,
                    counter + 1,
                    action,
                )
                reasoning = (
                    "Auto-resolve menu by selecting default option."
                    if action in {"0", "RETURN", "1"}
                    else "Auto-exit menu after repeated failed attempts."
                )
                return {
                    "action": action,
                    "reasoning": reasoning,
                }

        return None

    def _dump_screen(self, raw_text: str, clean_text: str) -> None:
        """Persist captured screen text for post-run verification."""
        if self._screen_dump_dir is None:
            return

        try:
            base = self._screen_dump_dir / f"turn_{self.turn:04d}"
            base.with_suffix(".ansi").write_text(raw_text or "", encoding="utf-8")
            base.with_suffix(".txt").write_text(clean_text or "", encoding="utf-8")
        except Exception as exc:  # noqa: BLE001 - diagnostics best-effort
            logger.debug("Failed to write screen dump: %s", exc)
