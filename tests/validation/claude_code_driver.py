#!/usr/bin/env python3
"""
Claude Code-driven CDDA game loop.

This script runs the game turn-by-turn, with Claude Code making strategic decisions.
Uses Claude Code subscription (no API costs).

How it works:
1. Script starts CDDA and navigates to gameplay
2. Each turn: Captures state, presents decision prompt
3. Waits for Claude Code to create /tmp/cdda_decision.json
4. Executes decision and continues
5. Logs all decisions to session file

Usage:
    python tests/validation/claude_code_driver.py --max-turns 10 --goal "survive 3 days"
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from cddai.config import get_cdda_executable_path, get_cdda_data_dir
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

logger = logging.getLogger(__name__)

DECISION_FILE = Path("/tmp/cdda_decision.json")
PROMPT_FILE = Path("/tmp/cdda_prompt.txt")


def wait_for_decision(timeout_seconds: int = 300) -> dict:
    """
    Wait for Claude Code to create decision file.

    Returns:
        dict: Decision with 'action' and 'reasoning' keys
    """
    print("\n" + "="*80)
    print("⏳ WAITING FOR CLAUDE CODE DECISION...")
    print(f"📁 Create decision file: {DECISION_FILE}")
    print("="*80)

    start_time = time.time()
    while time.time() - start_time < timeout_seconds:
        if DECISION_FILE.exists():
            try:
                with open(DECISION_FILE) as f:
                    decision = json.load(f)

                # Validate decision format
                if "action" not in decision:
                    print(f"❌ Invalid decision (missing 'action'): {decision}")
                    DECISION_FILE.unlink()
                    continue

                print(f"✅ Decision received: {decision}")
                DECISION_FILE.unlink()
                return decision

            except json.JSONDecodeError as e:
                print(f"❌ Invalid JSON in decision file: {e}")
                DECISION_FILE.unlink()
                time.sleep(1)
                continue
            except Exception as e:
                print(f"❌ Error reading decision: {e}")
                DECISION_FILE.unlink()
                time.sleep(1)
                continue

        time.sleep(0.5)

    print(f"\n⏰ TIMEOUT after {timeout_seconds}s waiting for decision")
    raise TimeoutError("Claude Code did not provide decision in time")


def present_decision_prompt(
    turn: int,
    goal: str,
    game_state: dict,
    relevant_knowledge: list[str],
    context_analysis: dict,
) -> None:
    """Present decision prompt to Claude Code (stdout and file)."""

    prompt = f"""
{'='*80}
🎮 CDDA SURVIVAL - TURN {turn}
{'='*80}

📋 GOAL: {goal}

🎯 GAME STATE:
{json.dumps(game_state, indent=2)}

📚 RELEVANT KNOWLEDGE:
{chr(10).join(f"  - {k}" for k in relevant_knowledge[:5])}

🧠 CONTEXT ANALYSIS:
{json.dumps(context_analysis, indent=2)}

{'='*80}
💭 CLAUDE CODE: What action should the AI take?
{'='*80}

Required: Create {DECISION_FILE} with:
{{
  "action": "key_to_press",
  "reasoning": "why this action helps achieve the goal"
}}

Examples:
  {{"action": "e", "reasoning": "Open door to search for food supplies"}}
  {{"action": "i", "reasoning": "Check inventory for water bottles"}}
  {{"action": ".", "reasoning": "Wait and recover stamina before moving"}}

"""

    print(prompt)

    # Also save to file for easy reference
    with open(PROMPT_FILE, "w") as f:
        f.write(prompt)

    print(f"📄 Full prompt saved to: {PROMPT_FILE}")


def main() -> int:
    """Run Claude Code-driven game session."""

    parser = argparse.ArgumentParser(description="Claude Code-driven CDDA gameplay")
    parser.add_argument("--max-turns", type=int, default=10, help="Maximum turns to play")
    parser.add_argument("--goal", type=str, default="survive 3 days", help="Goal for the AI")
    parser.add_argument("--session-name", type=str, default=f"claude_code_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}", help="Session name for logs")
    parser.add_argument("--log-level", type=str, default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])

    args = parser.parse_args()

    # Configure logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("\n" + "="*80)
    print("🚀 CLAUDE CODE-DRIVEN CDDA SESSION")
    print("="*80)
    print(f"Goal: {args.goal}")
    print(f"Max turns: {args.max_turns}")
    print(f"Session: {args.session_name}")
    print("="*80 + "\n")

    # Initialize components
    cdda_executable = get_cdda_executable_path()
    cdda_data_dir = get_cdda_data_dir()
    log_path = PROJECT_ROOT / "logs" / f"{args.session_name}.jsonl"

    session_manager = SessionManager(cdda_executable, verify_initial_state=True)
    terminal = TerminalController(cdda_executable)
    screen_capture = ScreenCapture(terminal)
    screen_parser = ScreenParser()
    json_reader = JSONReader(cdda_data_dir)
    state_composer = StateComposer()
    knowledge_base = KnowledgeBase(PROJECT_ROOT / "data" / "knowledge_base")
    context_analyzer = ContextAnalyzer()
    goal_manager = GoalManager()
    decision_logger = DecisionLogger(log_path)

    goal_manager.set_goal(args.goal)

    try:
        print("🎬 Starting CDDA session...")
        with session_manager:
            terminal.spawn_game()
            print("✅ CDDA spawned successfully")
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

            # Start decision logging session
            decision_logger.start_session()

            # Game loop
            for turn in range(1, args.max_turns + 1):
                print(f"\n{'='*80}")
                print(f"🔄 TURN {turn}/{args.max_turns}")
                print(f"{'='*80}\n")

                # Capture current state
                screen_text = screen_capture.capture_screen()
                parsed_state = screen_parser.parse_state(screen_text)

                # Read JSON data (skip if no save file)
                json_data = json_reader.read_save_file("default")

                # Compose GameState
                game_state = state_composer.compose_state(parsed_state, json_data or {}, turn)

                # Analyze situation to get knowledge tags
                context_tags = context_analyzer.analyze_situation(game_state)

                # Load knowledge for those tags
                relevant_knowledge = knowledge_base.load_knowledge(context_tags)

                # Present decision prompt to Claude Code
                # Convert GameState to dict for prompt formatting
                from dataclasses import asdict
                game_state_dict = asdict(game_state)
                game_state_dict["timestamp"] = str(game_state_dict["timestamp"])  # Convert datetime to str

                present_decision_prompt(
                    turn=turn,
                    goal=args.goal,
                    game_state=game_state_dict,
                    relevant_knowledge=context_tags,
                    context_analysis={"tags": context_tags, "knowledge_loaded": len(relevant_knowledge) > 0},
                )

                # Wait for Claude Code decision
                try:
                    decision = wait_for_decision(timeout_seconds=300)
                except TimeoutError:
                    print("\n⏰ No decision received, ending session")
                    break

                # Execute decision
                action = decision["action"]
                reasoning = decision.get("reasoning", "No reasoning provided")

                print(f"\n⚡ Executing action: '{action}'")
                print(f"💭 Reasoning: {reasoning}")

                success = terminal.send_keypress(action)
                if not success:
                    print(f"⚠️  Warning: Failed to send keypress '{action}'")

                # Log decision
                decision_logger.log_decision(
                    turn=turn,
                    state=game_state,
                    context_tags=context_tags,
                    action=action,
                    reasoning=reasoning,
                    execution_time_ms=0,  # Not measuring in this mode
                )

                # Brief pause before next turn
                time.sleep(1)

                # Check if goal achieved
                if goal_manager.is_complete(game_state):
                    print(f"\n🎉 GOAL ACHIEVED: {args.goal}")
                    break

            print("\n" + "="*80)
            print("🏁 SESSION COMPLETE")
            print("="*80)
            print(f"Turns completed: {turn}")
            print(f"Decision log: {log_path}")
            print("="*80 + "\n")

            return 0

    except KeyboardInterrupt:
        print("\n\n⚠️  Session interrupted by user")
        return 1
    except Exception as exc:
        print(f"\n\n❌ Error during session: {exc}")
        logger.exception("Session failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
