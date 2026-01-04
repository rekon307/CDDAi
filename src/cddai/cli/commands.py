"""Click-based CLI for CDDAi autonomous gameplay sessions."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import click

from cddai.decision.ai_interface import AIInterface
from cddai.decision.decision_engine import DecisionEngine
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


@click.group()
@click.version_option(version="0.1.0", prog_name="cddai")
def main() -> None:
    """CDDAi - AI agent for playing Cataclysm: Dark Days Ahead."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


@main.group()
def agent() -> None:
    """Autonomous agent commands."""
    pass


@agent.command()
@click.option(
    "--goal",
    required=True,
    help="High-level objective for the agent (e.g., 'survive 3 days')",
)
@click.option(
    "--max-turns",
    default=1000,
    type=int,
    help="Maximum turns before stopping (default: 1000)",
)
@click.option(
    "--cdda-path",
    type=click.Path(exists=True, path_type=Path),
    help="Path to CDDA executable",
)
@click.option(
    "--data-path",
    type=click.Path(exists=True, path_type=Path),
    help="Path to CDDA data directory",
)
@click.option(
    "--log-dir",
    type=click.Path(path_type=Path),
    default="data/logs",
    help="Directory for decision logs (default: data/logs)",
)
@click.option(
    "--kb-path",
    type=click.Path(path_type=Path),
    default="data/knowledge",
    help="Path to knowledge base directory (default: data/knowledge)",
)
def start(
    goal: str,
    max_turns: int,
    cdda_path: Path | None,
    data_path: Path | None,
    log_dir: Path,
    kb_path: Path,
) -> None:
    """Start an autonomous gameplay session with the specified goal."""
    click.echo(f"Starting CDDAi agent with goal: {goal}")
    click.echo(f"Maximum turns: {max_turns}")

    # Validate paths
    if cdda_path and not cdda_path.exists():
        click.echo(f"Error: CDDA executable not found at {cdda_path}", err=True)
        sys.exit(1)

    if data_path and not data_path.exists():
        click.echo(f"Error: CDDA data directory not found at {data_path}", err=True)
        sys.exit(1)

    # Initialize components
    try:
        click.echo("Initializing components...")

        # Layer 1: Execution
        terminal = TerminalController(
            cdda_executable=str(cdda_path) if cdda_path else None,
            data_directory=str(data_path) if data_path else None,
        )

        # Layer 2: Perception
        screen_capture = ScreenCapture(terminal)
        screen_parser = ScreenParser()
        json_reader = JSONReader(data_dir=data_path if data_path else Path.cwd())
        state_composer = StateComposer()

        # Layer 3: Knowledge
        knowledge_base = KnowledgeBase(knowledge_path=kb_path)
        context_analyzer = ContextAnalyzer()

        # Layer 4: Decision
        ai_interface = AIInterface()
        goal_manager = GoalManager()
        decision_logger = DecisionLogger(log_dir=log_dir)

        # Layer 4: Decision Engine (orchestrator)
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

        click.echo("Components initialized successfully")
        click.echo(f"Log directory: {log_dir}")
        click.echo(f"Knowledge base: {kb_path}")
        click.echo("")

        # Run the session
        engine.run_session(goal=goal, max_turns=max_turns)

        click.echo("\nSession completed successfully")

    except KeyboardInterrupt:
        click.echo("\n\nSession interrupted by user (Ctrl+C)", err=True)
        sys.exit(130)
    except Exception as exc:
        click.echo(f"\nError during session: {exc}", err=True)
        logger.exception("Session failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
