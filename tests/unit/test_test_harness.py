"""Unit tests for 3-day survival test harness."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

# Import the test harness module
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tests.validation.test_harness_3day_survival import TestHarness, TestResult


class TestTestHarness:
    """Test the TestHarness class."""

    def test_init(self) -> None:
        """Test TestHarness initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir)
            harness = TestHarness(output_dir, "test_batch")

            assert harness.output_dir == output_dir
            assert harness.batch_name == "test_batch"
            assert harness.results == []
            assert harness.start_time is not None

    def test_parse_decision_log_valid(self) -> None:
        """Test parsing a valid decision log file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "test_session.jsonl"

            # Create a sample decision log
            decisions = [
                {"turn": 1, "action": "move_north", "execution_time_ms": 1200},
                {"turn": 2, "action": "pickup_item", "execution_time_ms": 1500},
                {"turn": 3, "action": "eat_food", "execution_time_ms": 1800},
            ]

            with open(log_path, "w") as f:
                for decision in decisions:
                    f.write(json.dumps(decision) + "\n")

            # Parse the log
            harness = TestHarness(Path(tmpdir), "test")
            metrics = harness._parse_decision_log(log_path)

            assert metrics["decision_count"] == 3
            assert metrics["avg_latency_ms"] == 1500.0  # (1200 + 1500 + 1800) / 3
            assert metrics["max_latency_ms"] == 1800.0

    def test_parse_decision_log_missing_file(self) -> None:
        """Test parsing when log file doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            harness = TestHarness(Path(tmpdir), "test")
            metrics = harness._parse_decision_log(Path(tmpdir) / "nonexistent.jsonl")

            assert metrics == {}

    def test_parse_decision_log_empty_file(self) -> None:
        """Test parsing an empty log file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "empty.jsonl"
            log_path.touch()

            harness = TestHarness(Path(tmpdir), "test")
            metrics = harness._parse_decision_log(log_path)

            assert metrics == {}

    def test_parse_decision_log_malformed_json(self) -> None:
        """Test parsing a log file with malformed JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = Path(tmpdir) / "malformed.jsonl"

            with open(log_path, "w") as f:
                f.write("not valid json\n")

            harness = TestHarness(Path(tmpdir), "test")
            metrics = harness._parse_decision_log(log_path)

            assert metrics == {}

    def test_build_report_structure(self) -> None:
        """Test that generated report has expected structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            harness = TestHarness(Path(tmpdir), "test_batch")

            # Add some test results
            harness.results = [
                TestResult(
                    attempt_number=1,
                    success=True,
                    survival_time_minutes=4320.0,
                    failure_mode="success",
                    decision_count=250,
                    avg_latency_ms=1500.0,
                    max_latency_ms=2000.0,
                    log_file="test1.jsonl",
                    duration_seconds=600.0,
                ),
                TestResult(
                    attempt_number=2,
                    success=False,
                    survival_time_minutes=1200.0,
                    failure_mode="starvation",
                    decision_count=80,
                    avg_latency_ms=1400.0,
                    max_latency_ms=1800.0,
                    log_file="test2.jsonl",
                    duration_seconds=180.0,
                ),
            ]

            # Build report
            report = harness._build_report(
                total_attempts=2,
                success_count=1,
                success_rate=50.0,
                avg_latency=1450.0,
                min_latency=1400.0,
                max_latency=2000.0,
                failure_modes={"starvation": 1},
                total_duration=780.0,
            )

            # Verify report contains expected sections
            assert "# 3-Day Survival Test Summary" in report
            assert "## Summary Metrics" in report
            assert "## Test Results" in report
            assert "## Failure Analysis" in report
            assert "## Performance Metrics" in report
            assert "50.0%" in report  # success rate
            assert "1450.0ms" in report  # avg latency
            assert "test_batch" in report

    def test_display_attempt_summary(self, capsys) -> None:
        """Test that attempt summary displays correctly."""
        with tempfile.TemporaryDirectory() as tmpdir:
            harness = TestHarness(Path(tmpdir), "test")

            result = TestResult(
                attempt_number=1,
                success=True,
                survival_time_minutes=4320.0,
                failure_mode="success",
                decision_count=250,
                avg_latency_ms=1500.0,
                max_latency_ms=2000.0,
                log_file="test.jsonl",
                duration_seconds=600.0,
            )

            harness._display_attempt_summary(result)
            captured = capsys.readouterr()

            assert "✓ SUCCESS" in captured.out
            assert "4320.0 minutes" in captured.out
            assert "250" in captured.out
            assert "1500.0 ms" in captured.out

    def test_display_attempt_summary_failure(self, capsys) -> None:
        """Test that failure summary includes failure mode."""
        with tempfile.TemporaryDirectory() as tmpdir:
            harness = TestHarness(Path(tmpdir), "test")

            result = TestResult(
                attempt_number=1,
                success=False,
                survival_time_minutes=1200.0,
                failure_mode="starvation",
                decision_count=80,
                avg_latency_ms=1400.0,
                max_latency_ms=1800.0,
                log_file="test.jsonl",
                duration_seconds=180.0,
            )

            harness._display_attempt_summary(result)
            captured = capsys.readouterr()

            assert "✗ FAILURE" in captured.out
            assert "starvation" in captured.out


class TestTestResult:
    """Test the TestResult dataclass."""

    def test_creation_success(self) -> None:
        """Test creating a successful test result."""
        result = TestResult(
            attempt_number=1,
            success=True,
            survival_time_minutes=4320.0,
            failure_mode="success",
            decision_count=250,
            avg_latency_ms=1500.0,
            max_latency_ms=2000.0,
            log_file="test.jsonl",
            duration_seconds=600.0,
        )

        assert result.attempt_number == 1
        assert result.success is True
        assert result.failure_mode == "success"
        assert result.error_message is None

    def test_creation_failure(self) -> None:
        """Test creating a failed test result with error message."""
        result = TestResult(
            attempt_number=2,
            success=False,
            survival_time_minutes=0.0,
            failure_mode="crash",
            decision_count=0,
            avg_latency_ms=0.0,
            max_latency_ms=0.0,
            log_file="test.jsonl",
            duration_seconds=10.0,
            error_message="System crashed during test",
        )

        assert result.success is False
        assert result.error_message == "System crashed during test"


class TestInfrastructureSetup:
    """Test that infrastructure files and directories were created correctly."""

    def test_logs_directory_exists(self) -> None:
        """Test that logs directory exists."""
        logs_dir = Path(__file__).parent.parent.parent / "logs"
        assert logs_dir.exists(), "logs/ directory should exist"

    def test_template_file_exists(self) -> None:
        """Test that test summary template exists."""
        template_path = Path(__file__).parent.parent.parent / "logs" / "test_summary_template.md"
        assert template_path.exists(), "test_summary_template.md should exist"

        # Verify template has expected placeholders
        content = template_path.read_text()
        assert "{{DATE}}" in content
        assert "{{SUCCESS_RATE}}" in content
        assert "{{AVG_LATENCY}}" in content

    def test_examples_directory_exists(self) -> None:
        """Test that examples directory exists."""
        examples_dir = Path(__file__).parent.parent.parent / "docs" / "examples"
        assert examples_dir.exists(), "docs/examples/ directory should exist"

        readme_path = examples_dir / "README.md"
        assert readme_path.exists(), "docs/examples/README.md should exist"

    def test_test_harness_script_exists(self) -> None:
        """Test that test harness script exists and is executable."""
        harness_path = Path(__file__).parent.parent / "validation" / "test_harness_3day_survival.py"
        assert harness_path.exists(), "test_harness_3day_survival.py should exist"

        # Verify it's a valid Python file by checking shebang
        first_line = harness_path.read_text().split("\n")[0]
        assert first_line.startswith("#!"), "Test harness should have shebang line"
