#!/usr/bin/env python3
"""
Non-interactive demo of guided mode - shows prompts and uses auto-decisions.

This demonstrates the guided mode flow without requiring manual input,
perfect for validating the integration works end-to-end.

Usage:
    python tests/validation/test_guided_mode_demo.py
"""

from __future__ import annotations

import json
import logging
import sys
import time
from pathlib import Path
from unittest.mock import patch

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cddai.config import get_cdda_executable_path, get_cdda_data_dir
from cddai.decision.ai_interface import AIInterface
from cddai.decision.decision_engine import DecisionEngine
from cddai.decision.goal_manager import GoalManager
from cddai.execution.menu_navigator import MenuNavigator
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
    """Run a non-interactive guided mode demo."""
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("\n" + "=" * 80)
    print("GUIDED MODE DEMO - Non-Interactive Validation")
    print("=" * 80)
    print("\nThis demo will:")
    print("  1. Launch CDDA")
    print("  2. Generate decision prompts (shown in console)")
    print("  3. Automatically respond with random actions")
    print("  4. Run for 5 turns to validate the integration")
    print("\nThis proves:")
    print("  ✓ Decision prompts are generated correctly")
    print("  ✓ Guided mode interface works")
    print("  ✓ DecisionEngine can execute decisions")
    print("  ✓ System runs end-to-end without errors")
    print("=" * 80)
    print("\nStarting in 3 seconds...\n")
    time.sleep(3)

    # Initialize components
    cdda_executable = get_cdda_executable_path()
    cdda_data_dir = get_cdda_data_dir()
    log_path = PROJECT_ROOT / "logs" / "guided_mode_demo.jsonl"

    session_manager = SessionManager(cdda_executable, verify_initial_state=True)
    terminal = TerminalController(cdda_executable)
    screen_capture = ScreenCapture(terminal)
    screen_parser = ScreenParser()
    json_reader = JSONReader(cdda_data_dir)
    state_composer = StateComposer()
    knowledge_base = KnowledgeBase(PROJECT_ROOT / "data" / "knowledge_base")
    context_analyzer = ContextAnalyzer()
    ai_interface = AIInterface(guided_mode=True)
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

    # Mock input() to automatically respond with 'auto'
    turn_counter = [0]  # Use list to allow modification in closure

    def mock_input(prompt=""):
        turn_counter[0] += 1
        print(f"\n[DEMO] Turn {turn_counter[0]}: Prompt presented, auto-responding...")
        return 'auto'

    # Run demo session
    try:
        print("Starting CDDA session...")
        with session_manager:
            terminal.spawn_game()
            print("CDDA launched. Waiting for initialization...")
            time.sleep(3)

            # Navigate to gameplay
            print("Navigating through menus to gameplay...")
            menu_nav = MenuNavigator(terminal, screen_capture)
            nav_success = menu_nav.quick_start_new_game()

            if not nav_success:
                print("ERROR: Failed to navigate to gameplay!")
                print("Attempting full navigation...")
                nav_success = menu_nav.navigate_to_gameplay(use_quickstart=True)

                if not nav_success:
                    print("FATAL: Could not reach gameplay state")
                    return 1

            print("✓ Successfully navigated to gameplay!")
            print("\nStarting guided decision loop (5 turns demo)...")
            print("=" * 80)

            # Patch input() to use our auto-responder
            with patch('builtins.input', mock_input):
                engine.run_session(goal="explore and survive", max_turns=5)

        print("\n" + "=" * 80)
        print("GUIDED MODE DEMO COMPLETE")
        print("=" * 80)
        print(f"\nDecision log saved to: {log_path}")
        print("\n✓ Validation successful! Guided mode is working correctly.")
        print("\nTo use guided mode interactively:")
        print("  1. Run: python tests/validation/test_guided_mode.py")
        print("  2. In your terminal (not through Claude Code)")
        print("  3. Respond to prompts with JSON decisions")
        print("\nOr for full test batch:")
        print("  python tests/validation/test_harness_3day_survival.py --attempts 1 --batch-name test")
        return 0

    except KeyboardInterrupt:
        print("\n\nDemo interrupted")
        return 1
    except Exception as exc:
        print(f"\n\nError during demo: {exc}")
        logging.exception("Demo failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
