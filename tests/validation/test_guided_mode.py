#!/usr/bin/env python3
"""
Quick validation test for guided mode AIInterface.

Runs a short session (5-10 turns) to validate the interactive decision loop
using Claude Code subscription instead of external API calls.

Usage:
    python tests/validation/test_guided_mode.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cddai.config import get_cdda_executable_path, get_cdda_data_dir
from cddai.decision.ai_interface import AIInterface
from cddai.decision.decision_engine import DecisionEngine
from cddai.decision.goal_manager import GoalManager
from cddai.execution.session_manager import SessionManager
from cddai.execution.terminal_controller import TerminalController
from cddai.knowledge.context_analyzer import ContextAnalyzer
from cddai.knowledge.knowledge_base import KnowledgeBase
from cddai.logging.decision_logger import DecisionLogger
from cddai.perception.json_reader import JSONReader
from cddai.perception.screen_capture import ScreenCapture
from cddai.perception.screen_parser import ScreenParser
from cddai.perception.state_composer import StateComposer


def main() -> int:
    """Run a short guided mode test session."""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("\n" + "=" * 80)
    print("GUIDED MODE TEST - Interactive Decision Loop")
    print("=" * 80)
    print("\nThis test will:")
    print("  1. Launch CDDA")
    print("  2. Present decision prompts to you")
    print("  3. Execute your decisions")
    print("  4. Run for 10 turns then stop")
    print("\nYou can provide decisions in three ways:")
    print("  - Paste JSON: {\"action\": \"k\", \"reasoning\": \"move north\"}")
    print("  - Type 'auto': Random fallback decision")
    print("  - Type 'quit': Stop session")
    print("=" * 80)
    print("\nPress Enter to start...")
    input()

    # Initialize components
    cdda_executable = get_cdda_executable_path()
    cdda_data_dir = get_cdda_data_dir()
    log_path = PROJECT_ROOT / "logs" / "guided_mode_test.jsonl"

    session_manager = SessionManager(cdda_executable, verify_initial_state=True)
    terminal = TerminalController(cdda_executable)
    screen_capture = ScreenCapture(terminal)
    screen_parser = ScreenParser()
    json_reader = JSONReader(cdda_data_dir)
    state_composer = StateComposer()
    knowledge_base = KnowledgeBase(PROJECT_ROOT / "data" / "knowledge_base")
    context_analyzer = ContextAnalyzer()
    ai_interface = AIInterface(guided_mode=True)  # GUIDED MODE ENABLED
    goal_manager = GoalManager()
    decision_logger = DecisionLogger(log_path)

    engine = DecisionEngine(
        terminal=terminal,
        screen_capture=screen_capture,
        screen_parser=screen_parser,
        json_reader=json_reader,
        state_composer=state_composer,
        knowledge_base=knowledge_base,
        context_analyzer=context_analyzer,
        ai_interface=ai_interface,
        goal_manager=goal_manager,
        decision_logger=decision_logger,
    )

    # Run short session
    try:
        print("\nStarting CDDA session...")
        with session_manager:
            terminal.spawn_game()
            print("CDDA launched. Waiting 5 seconds for initialization...")
            import time
            time.sleep(5)

            print("\nStarting guided decision loop (10 turns)...")
            print("=" * 80)
            engine.run_session(goal="explore and survive", max_turns=10)

        print("\n" + "=" * 80)
        print("GUIDED MODE TEST COMPLETE")
        print("=" * 80)
        print(f"\nDecision log saved to: {log_path}")
        print("Review the log to see all decisions made during the session.")
        return 0

    except KeyboardInterrupt:
        print("\n\nSession interrupted by user")
        return 1
    except Exception as exc:
        print(f"\n\nError during session: {exc}")
        logging.exception("Session failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
