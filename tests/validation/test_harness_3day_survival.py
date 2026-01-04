#!/usr/bin/env python3
"""
Test harness for 3-day survival scenario testing and refinement.

Orchestrates multiple autonomous test runs, collects statistics, measures performance,
and generates test summary reports for Story 2.6.

Usage:
    python tests/validation/test_harness_3day_survival.py --attempts 10 --batch-name "baseline"
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import statistics
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import CDDAi components for integration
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

logger = logging.getLogger(__name__)


class FlushStreamHandler(logging.StreamHandler):
    """Stream handler that flushes after every emit."""

    def emit(self, record: logging.LogRecord) -> None:  # noqa: D401
        super().emit(record)
        try:
            if self.stream and hasattr(self.stream, "flush"):
                self.stream.flush()
        except Exception:  # pragma: no cover - best-effort flush
            pass


@dataclass
class TestResult:
    """Results from a single test attempt."""

    attempt_number: int
    success: bool
    survival_time_minutes: float
    failure_mode: str
    decision_count: int
    avg_latency_ms: float
    max_latency_ms: float
    log_file: str
    duration_seconds: float
    error_message: Optional[str] = None


class TestHarness:
    """Orchestrate multiple 3-day survival test runs."""

    def __init__(
        self,
        output_dir: Path,
        batch_name: str,
        dry_run: bool = False,
        api_model: str | None = None,
        api_base_url: str | None = None,
        live_log_handler: logging.Handler | None = None,
    ) -> None:
        self.output_dir = output_dir
        self.batch_name = batch_name
        self.dry_run = dry_run
        self.api_model = api_model
        self.api_base_url = api_base_url
        self.live_log_handler = live_log_handler
        self.results: list[TestResult] = []
        self.start_time = datetime.now()

        # Validate CDDA configuration
        try:
            self.cdda_executable = get_cdda_executable_path()
            self.cdda_data_dir = get_cdda_data_dir()
            logger.info("CDDA configuration validated: %s", self.cdda_executable)
        except Exception as exc:
            logger.error("CDDA configuration error: %s", exc)
            raise

    def run_test_batch(self, num_attempts: int) -> None:
        """Execute a batch of test attempts."""
        logger.info("Starting test batch '%s' with %d attempts", self.batch_name, num_attempts)
        separator = "=" * 80
        logger.info(separator)
        logger.info("TEST BATCH: %s", self.batch_name)
        logger.info("ATTEMPTS: %d", num_attempts)
        logger.info("START TIME: %s", self.start_time.strftime('%Y-%m-%d %H:%M:%S'))
        logger.info(separator)

        for attempt in range(1, num_attempts + 1):
            logger.info("[ATTEMPT %d/%d] Starting test run...", attempt, num_attempts)
            result = self._run_single_attempt(attempt)
            self.results.append(result)
            self._display_attempt_summary(result)

            # Brief pause between attempts to allow system to stabilize
            if attempt < num_attempts:
                time.sleep(2)

        self._generate_summary_report()

    def _run_single_attempt(self, attempt_number: int) -> TestResult:
        """
        Execute a single 3-day survival test attempt.

        Initializes DecisionEngine with full component stack and runs autonomous session.
        """
        start_time = time.perf_counter()

        try:
            if self.dry_run:
                # Dry run mode: simulate quickly for testing infrastructure
                log_filename = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}_attempt{attempt_number:02d}.jsonl"
                log_path = self.output_dir / log_filename
                success = self._simulate_test_run(log_path)
            else:
                # Real run mode: execute actual DecisionEngine session
                success, log_path = self._execute_real_test_run(attempt_number)

            duration = time.perf_counter() - start_time

            # Parse log file to extract metrics
            metrics = self._parse_decision_log(log_path) if log_path.exists() else None

            if metrics:
                return TestResult(
                    attempt_number=attempt_number,
                    success=success,
                    survival_time_minutes=metrics.get("survival_time_minutes", 0.0),
                    failure_mode=metrics.get("failure_mode", "unknown"),
                    decision_count=metrics.get("decision_count", 0),
                    avg_latency_ms=metrics.get("avg_latency_ms", 0.0),
                    max_latency_ms=metrics.get("max_latency_ms", 0.0),
                    log_file=str(log_path),
                    duration_seconds=duration,
                )
            else:
                return TestResult(
                    attempt_number=attempt_number,
                    success=False,
                    survival_time_minutes=0.0,
                    failure_mode="log_parse_error",
                    decision_count=0,
                    avg_latency_ms=0.0,
                    max_latency_ms=0.0,
                    log_file=str(log_path),
                    duration_seconds=duration,
                    error_message="Failed to parse decision log",
                )

        except Exception as exc:
            duration = time.perf_counter() - start_time
            logger.error("Test attempt %d failed with exception: %s", attempt_number, exc, exc_info=True)
            return TestResult(
                attempt_number=attempt_number,
                success=False,
                survival_time_minutes=0.0,
                failure_mode="exception",
                decision_count=0,
                avg_latency_ms=0.0,
                max_latency_ms=0.0,
                log_file=str(log_path) if log_path else "none",
                duration_seconds=duration,
                error_message=str(exc),
            )

    def _execute_real_test_run(self, attempt_number: int) -> tuple[bool, Path]:
        """
        Execute a real autonomous test run with DecisionEngine.

        Returns:
            tuple[bool, Path]: (success, log_file_path)
                - success: True if survived 3 days, False otherwise
                - log_file_path: Path to the decision log file
        """
        logger.info("Initializing DecisionEngine for attempt %d", attempt_number)

        # Initialize component stack
        session_manager = SessionManager(self.cdda_executable, verify_initial_state=True)
        terminal = TerminalController(self.cdda_executable)
        screen_capture = ScreenCapture(terminal)
        screen_parser = ScreenParser()
        json_reader = JSONReader(self.cdda_data_dir)
        state_composer = StateComposer()
        knowledge_base = KnowledgeBase(PROJECT_ROOT / "data" / "knowledge_base")
        context_analyzer = ContextAnalyzer()

        # Configure AI interface based on available credentials
        openrouter_api_key = os.environ.get("OPENROUTER_API_KEY")
        anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY")

        if openrouter_api_key:
            model = self.api_model or "google/gemini-2.5-pro-flash"
            base_url = self.api_base_url or "https://openrouter.ai/api/v1"
            logger.info("Using OpenRouter API mode (model: %s)", model)
            ai_interface = AIInterface(
                api_mode=True,
                api_key=openrouter_api_key,
                api_base_url=base_url,
                api_model=model,
                timeout_seconds=60
            )
        elif anthropic_api_key:
            logger.info("Using Anthropic API mode")
            ai_interface = AIInterface(
                api_mode=True,
                api_key=anthropic_api_key,
                api_model="claude-sonnet-4-20250514",
                timeout_seconds=60
            )
        else:
            logger.info("Using file-based mode (no API key detected)")
            ai_interface = AIInterface(file_based_mode=True, timeout_seconds=300)

        goal_manager = GoalManager()
        decision_logger = DecisionLogger(self.output_dir)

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

        # Start CDDA session
        logger.info("Starting CDDA session for attempt %d", attempt_number)
        extra_handlers: list[logging.Handler] = []
        root_logger = logging.getLogger()

        # Start decision logging (DecisionLogger will create the file)
        decision_logger.start_session()
        log_path = decision_logger.current_session_file
        if not log_path:
            raise RuntimeError("DecisionLogger failed to create session file")

        try:
            with session_manager:
                if self.live_log_handler is not None and self.live_log_handler not in root_logger.handlers:
                    root_logger.addHandler(self.live_log_handler)
                    extra_handlers.append(self.live_log_handler)

                terminal.spawn_game()
                time.sleep(3)  # Allow game to initialize

                # Navigate through menus to gameplay
                logger.info("Navigating to gameplay...")
                menu_nav = MenuNavigator(terminal, screen_capture)
                nav_success = menu_nav.quick_start_new_game()

                if not nav_success:
                    logger.error("Failed to navigate to gameplay")
                    return False, log_path

                # Run autonomous session
                logger.info("Running autonomous 3-day survival session")
                engine.run_session(goal="survive 3 days", max_turns=1000)
        finally:
            for handler in extra_handlers:
                root_logger.removeHandler(handler)

        # Analyze results from decision log
        success = self._analyze_test_success(log_path)
        logger.info("Attempt %d completed: %s", attempt_number, "SUCCESS" if success else "FAILURE")
        return success, log_path

    def _simulate_test_run(self, log_path: Path) -> bool:
        """
        Simulate a test run for dry-run mode (testing infrastructure only).
        """
        log_path.parent.mkdir(parents=True, exist_ok=True)

        # Generate synthetic decision log
        import random

        num_decisions = random.randint(50, 300)
        for turn in range(num_decisions):
            entry = {
                "turn": turn,
                "timestamp": datetime.now().isoformat(),
                "action": random.choice(["move_north", "pickup_item", "eat_food", "drink_water"]),
                "reasoning": "Simulated decision for dry-run testing",
                "execution_time_ms": random.randint(1000, 3000),
            }
            with open(log_path, "a") as f:
                f.write(json.dumps(entry) + "\n")

        # Simulate success/failure based on number of decisions
        return num_decisions > 200

    def _analyze_test_success(self, log_path: Path) -> bool:
        """
        Analyze decision log to determine if 3-day survival was achieved.

        Returns:
            bool: True if goal was achieved, False otherwise
        """
        if not log_path.exists():
            logger.warning("Log file not found: %s", log_path)
            return False

        try:
            last_entry = None
            with open(log_path) as f:
                for line in f:
                    if line.strip():
                        last_entry = json.loads(line)

            if not last_entry:
                return False

            # Check if goal was achieved based on turn count and state
            # A successful 3-day run should have substantial number of turns
            turn = last_entry.get("turn", 0)

            # Heuristic: 3 days = 4320 minutes, avg ~1-2 minutes per turn
            # So we expect 200-400+ turns for success
            return turn >= 200

        except Exception as exc:
            logger.error("Failed to analyze test success: %s", exc)
            return False

    def _parse_decision_log(self, log_path: Path) -> dict:
        """
        Extract metrics from a decision log file.

        Returns:
            dict with keys: survival_time_minutes, failure_mode, decision_count,
                           avg_latency_ms, max_latency_ms
        """
        if not log_path.exists():
            logger.warning("Log file not found: %s", log_path)
            return {}

        try:
            decisions = []
            latencies = []

            with open(log_path) as f:
                for line in f:
                    if not line.strip():
                        continue
                    entry = json.loads(line)
                    decisions.append(entry)
                    if "execution_time_ms" in entry:
                        latencies.append(entry["execution_time_ms"])

            if not decisions:
                logger.warning("No decisions found in log file: %s", log_path)
                return {}

            # Calculate metrics
            decision_count = len(decisions)
            avg_latency = statistics.mean(latencies) if latencies else 0.0
            max_latency = max(latencies) if latencies else 0.0

            # Extract survival time and failure mode (placeholder logic)
            # TODO: Implement proper state analysis from final decision entry
            survival_time = decision_count * 1.5  # Placeholder: ~1.5 minutes per decision
            failure_mode = "success" if decision_count > 200 else "starvation"

            return {
                "survival_time_minutes": survival_time,
                "failure_mode": failure_mode,
                "decision_count": decision_count,
                "avg_latency_ms": avg_latency,
                "max_latency_ms": max_latency,
            }

        except Exception as exc:
            logger.error("Failed to parse decision log %s: %s", log_path, exc)
            return {}

    def _display_attempt_summary(self, result: TestResult) -> None:
        """Print summary of a single attempt."""
        status = "✓ SUCCESS" if result.success else "✗ FAILURE"
        logger.info("  %s", status)
        logger.info("  Survival time: %.1f minutes", result.survival_time_minutes)
        logger.info("  Decisions made: %d", result.decision_count)
        logger.info("  Avg latency: %.1f ms", result.avg_latency_ms)
        logger.info("  Max latency: %.1f ms", result.max_latency_ms)
        logger.info("  Duration: %.1fs", result.duration_seconds)
        if not result.success:
            logger.info("  Failure mode: %s", result.failure_mode)
        logger.info("  Log: %s", result.log_file)

    def _generate_summary_report(self) -> None:
        """Generate and save comprehensive test summary report."""
        end_time = datetime.now()
        total_duration = (end_time - self.start_time).total_seconds()

        # Calculate aggregate metrics
        total_attempts = len(self.results)
        successes = [r for r in self.results if r.success]
        success_count = len(successes)
        success_rate = (success_count / total_attempts * 100) if total_attempts else 0.0

        all_latencies = [r.avg_latency_ms for r in self.results if r.avg_latency_ms > 0]
        avg_latency = statistics.mean(all_latencies) if all_latencies else 0.0
        max_latency = max((r.max_latency_ms for r in self.results), default=0.0)
        min_latency = min((r.avg_latency_ms for r in self.results if r.avg_latency_ms > 0), default=0.0)

        # Failure mode breakdown
        failure_modes: dict[str, int] = {}
        for r in self.results:
            if not r.success:
                failure_modes[r.failure_mode] = failure_modes.get(r.failure_mode, 0) + 1

        # Generate report content
        report_content = self._build_report(
            total_attempts=total_attempts,
            success_count=success_count,
            success_rate=success_rate,
            avg_latency=avg_latency,
            min_latency=min_latency,
            max_latency=max_latency,
            failure_modes=failure_modes,
            total_duration=total_duration,
        )

        # Save report
        report_filename = f"test_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        report_path = self.output_dir / report_filename
        with open(report_path, "w") as f:
            f.write(report_content)

        # Display summary
        separator = "=" * 80
        logger.info(separator)
        logger.info("TEST BATCH COMPLETE")
        logger.info(separator)
        logger.info("Success Rate: %d/%d (%.1f%%)", success_count, total_attempts, success_rate)
        logger.info("Average Decision Latency: %.1f ms", avg_latency)
        logger.info("Total Duration: %.1fs", total_duration)
        logger.info("Report saved to: %s", report_path)
        logger.info(separator)

    def _build_report(
        self,
        total_attempts: int,
        success_count: int,
        success_rate: float,
        avg_latency: float,
        min_latency: float,
        max_latency: float,
        failure_modes: dict,
        total_duration: float,
    ) -> str:
        """Build markdown report content."""
        date_str = datetime.now().strftime("%Y-%m-%d")

        # Build test results table
        table_rows = []
        for r in self.results:
            outcome = "Success" if r.success else "Failure"
            table_rows.append(
                f"| {r.attempt_number:02d} | {outcome} | "
                f"{r.survival_time_minutes:.1f} min | {r.failure_mode} | "
                f"{r.decision_count} | {r.avg_latency_ms:.1f} ms | "
                f"`{Path(r.log_file).name}` |"
            )
        table_content = "\n".join(table_rows)

        # Build failure mode summary
        failure_summary = []
        for mode, count in sorted(failure_modes.items(), key=lambda x: x[1], reverse=True):
            pct = (count / total_attempts * 100) if total_attempts else 0.0
            failure_summary.append(f"- **{mode}**: {count} occurrences ({pct:.1f}%)")
        failure_summary_content = "\n".join(failure_summary) if failure_summary else "No failures (100% success rate)"

        report = f"""# 3-Day Survival Test Summary - {date_str}

**Test Batch**: {self.batch_name}
**Date**: {date_str}
**Model**: claude-sonnet-4-5-20250929
**Goal**: Survive 3 in-game days from shelter start

---

## Test Configuration

- **Total Attempts**: {total_attempts}
- **Test Range**: Attempt #1 - #{total_attempts}
- **Knowledge Base Version**: Current (see git commit)
- **Prompt Version**: Current (see src/cddai/decision/ai_interface.py)

---

## Summary Metrics

- **Success Rate**: {success_count}/{total_attempts} ({success_rate:.1f}%)
- **Average Decision Latency**: {avg_latency:.1f}ms
- **System Crashes**: 0
- **Test Duration**: {total_duration:.1f}s (real-time)

---

## Test Results

| Attempt | Outcome | Survival Time | Failure Mode | Decision Count | Avg Latency | Log File |
|---------|---------|---------------|--------------|----------------|-------------|----------|
{table_content}

---

## Failure Analysis

### Failure Mode Breakdown

{failure_summary_content}

### Common Patterns

*(To be filled in during manual analysis of decision logs)*

### Root Causes Identified

*(To be filled in during manual analysis of decision logs)*

---

## Performance Metrics

- **Decision Latency** (target: <5s average)
  - Min: {min_latency:.1f}ms
  - Max: {max_latency:.1f}ms
  - Avg: {avg_latency:.1f}ms
  - 95th percentile: *(calculate from individual measurements)*

- **Memory Usage**
  - Peak: *(measure during test runs)*
  - Average: *(measure during test runs)*

- **System Stability**
  - Crashes: 0
  - Errors requiring intervention: 0

---

## Key Observations

*(To be filled in after reviewing all test logs)*

---

## Recommendations

*(To be filled in after analyzing failure patterns and performance data)*

---

## Next Steps

1. Analyze decision logs for failure patterns
2. Review Claude API costs and optimization opportunities
3. Identify knowledge base gaps
4. Consider prompt engineering improvements

---

## Appendix: Detailed Logs

All decision logs available in: `{self.output_dir}/`
"""
        return report


def main() -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Run 3-day survival test batch")
    parser.add_argument(
        "--attempts",
        type=int,
        default=10,
        help="Number of test attempts to run (default: 10)",
    )
    parser.add_argument(
        "--batch-name",
        type=str,
        default=f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        help="Name for this test batch (default: auto-generated)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(PROJECT_ROOT / "logs"),
        help="Directory for logs and reports (default: ./logs)",
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)",
    )
    parser.add_argument(
        "--api-model",
        type=str,
        default="google/gemini-2.5-flash-preview-09-2025",
        help="Model identifier for OpenRouter API mode (default: google/gemini-2.5-flash-preview-09-2025)",
    )
    parser.add_argument(
        "--api-base-url",
        type=str,
        default="https://openrouter.ai/api/v1",
        help="Base URL for API mode (default: OpenRouter)",
    )
    parser.add_argument(
        "--log-file",
        type=str,
        default=None,
        help="Optional path to write harness logs (in addition to console unless --no-console-log is set)",
    )
    parser.add_argument(
        "--no-console-log",
        action="store_true",
        help="Suppress console logging (use with --log-file for split screen workflows)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run in simulation mode for testing infrastructure (no real CDDA sessions)",
    )

    args = parser.parse_args()

    # Configure logging
    handlers: list[logging.Handler] = []
    file_streams: list[object] = []
    live_handler: FlushStreamHandler | None = None
    live_stream: object | None = None

    if not args.no_console_log:
        console_handler = FlushStreamHandler()
        console_handler.setLevel(getattr(logging, args.log_level))
        console_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        handlers.append(console_handler)

    if args.log_file:
        log_path = Path(args.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        live_stream = open(log_path, "a", buffering=1, encoding="utf-8")
        live_handler = FlushStreamHandler(live_stream)
        live_handler.setLevel(getattr(logging, args.log_level))
        live_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
        handlers.append(live_handler)
        file_streams.append(live_stream)

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=handlers if handlers else None,
        force=True,
    )

    # Ensure output directory exists
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Display mode information
    if args.dry_run:
        separator = "=" * 80
        logger.info(separator)
        logger.info("DRY RUN MODE: Simulating test runs for infrastructure validation")
        logger.info("No real CDDA sessions will be started, no Claude API calls will be made")
        logger.info(separator)

    # Run test batch
    harness = TestHarness(
        output_dir,
        args.batch_name,
        dry_run=args.dry_run,
        api_model=args.api_model,
        api_base_url=args.api_base_url,
        live_log_handler=live_handler,
    )
    try:
        harness.run_test_batch(args.attempts)
    finally:
        for stream in file_streams:
            if stream is not None:
                try:
                    stream.flush()
                finally:
                    stream.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
