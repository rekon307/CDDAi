#!/usr/bin/env python3
"""
Run CDDA with Claude Code making decisions via file-based communication.

Uses your Claude Code subscription - no API costs!

Usage:
    python tests/validation/run_with_claude_code.py --max-turns 10 --goal "survive 3 days"
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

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
    parser = argparse.ArgumentParser(description="Run CDDA with Claude Code making decisions")
    parser.add_argument("--max-turns", type=int, default=100, help="Maximum turns")
    parser.add_argument("--goal", type=str, default="survive 3 days", help="Goal")
    parser.add_argument("--log-level", type=str, default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("\n" + "="*80)
    print("🚀 CDDA + CLAUDE CODE - FILE-BASED MODE")
    print("="*80)
    print(f"Goal: {args.goal}")
    print(f"Max turns: {args.max_turns}")
    print(f"Decision file: /tmp/cdda_decision.json")
    print(f"Prompt file: /tmp/cdda_prompt.txt")
    print("="*80 + "\n")

    # Initialize components
    cdda_executable = get_cdda_executable_path()
    cdda_data_dir = get_cdda_data_dir()
    log_dir = PROJECT_ROOT / "logs"

    session_manager = SessionManager(cdda_executable, verify_initial_state=True)
    terminal = TerminalController(cdda_executable)
    screen_capture = ScreenCapture(terminal)
    screen_parser = ScreenParser()
    json_reader = JSONReader(cdda_data_dir)
    state_composer = StateComposer()
    knowledge_base = KnowledgeBase(PROJECT_ROOT / "data" / "knowledge_base")
    context_analyzer = ContextAnalyzer()

    # FILE-BASED MODE: Claude Code provides decisions via /tmp files
    ai_interface = AIInterface(file_based_mode=True, timeout_seconds=300)

    goal_manager = GoalManager()
    decision_logger = DecisionLogger(log_dir)  # Pass directory, not file path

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

    try:
        print("🎬 Starting CDDA session...")
        with session_manager:
            terminal.spawn_game()
            print("✅ CDDA spawned")

            import time
            time.sleep(3)

            # Navigate to gameplay
            print("🧭 Navigating to gameplay...")
            menu_nav = MenuNavigator(terminal, screen_capture)
            nav_success = menu_nav.quick_start_new_game()

            if not nav_success:
                print("⚠️  Quick start failed, trying full navigation...")
                nav_success = menu_nav.navigate_to_gameplay(use_quickstart=True)

            if not nav_success:
                print("❌ Failed to reach gameplay!")
                return 1

            print("✅ Successfully navigated to gameplay!\n")
            print("="*80)
            print("🎮 STARTING GAME LOOP")
            print("Claude Code will receive decision prompts at /tmp/cdda_prompt.txt")
            print("Respond by creating /tmp/cdda_decision.json with your decision")
            print("="*80 + "\n")

            # Start decision logging
            decision_logger.start_session()
            log_path = decision_logger.current_session_file

            # Run autonomous session
            engine.run_session(goal=args.goal, max_turns=args.max_turns)

            print("\n" + "="*80)
            print("🏁 SESSION COMPLETE")
            print("="*80)
            print(f"Decision log: {log_path}")
            print("="*80 + "\n")

        return 0

    except KeyboardInterrupt:
        print("\n\n⚠️  Session interrupted by user")
        return 1
    except Exception as exc:
        print(f"\n\n❌ Error during session: {exc}")
        logging.exception("Session failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
