from __future__ import annotations

import json
from pathlib import Path

from src.cddai.logging.decision_logger import DecisionLogger
from src.cddai.models.game_state import GameState


def build_state() -> GameState:
    return GameState(
        health=90,
        thirst="Thirsty",
        hunger="Hungry",
        fatigue="Tired",
        morale=0,
        location="Shelter",
        visible_items=["water"],
        visible_threats=[],
        world_time=120,
        turn_number=5,
    )


def test_decision_logger_writes_entries(tmp_path: Path) -> None:
    logger = DecisionLogger(tmp_path)
    logger.start_session()
    assert logger.current_session_file is not None

    state = build_state()
    logger.log_decision(
        turn=5,
        state=state,
        context_tags=["general_survival"],
        reasoning="Check water",
        action="e",
        execution_time_ms=350,
    )

    with logger.current_session_file.open("r", encoding="utf-8") as handle:
        line = handle.readline()
    payload = json.loads(line)
    assert payload["turn"] == 5
    assert payload["action"] == "e"


def test_decision_logger_appends_errors(tmp_path: Path) -> None:
    logger = DecisionLogger(tmp_path)
    logger.start_session()
    logger.log_error("failure", "Something went wrong")

    with logger.current_session_file.open("r", encoding="utf-8") as handle:
        entries = [json.loads(line) for line in handle]

    assert entries[-1]["type"] == "error"
    assert entries[-1]["error_type"] == "failure"


def test_decision_logger_handles_concurrent_writes(tmp_path: Path) -> None:
    """Test that multiple rapid writes don't corrupt the JSONL file."""
    logger = DecisionLogger(tmp_path)
    logger.start_session()

    state = build_state()

    # Simulate rapid consecutive writes
    for i in range(10):
        logger.log_decision(
            turn=i,
            state=state,
            context_tags=["test"],
            reasoning=f"Decision {i}",
            action="w",
            execution_time_ms=100,
        )

    # Verify all entries are valid JSON and correctly written
    with logger.current_session_file.open("r", encoding="utf-8") as handle:
        lines = handle.readlines()

    assert len(lines) == 10
    for idx, line in enumerate(lines):
        entry = json.loads(line)  # Should not raise if JSON is valid
        assert entry["turn"] == idx
        assert entry["reasoning"] == f"Decision {idx}"


def test_decision_logger_session_filename_format(tmp_path: Path) -> None:
    """Test that session files follow the expected naming convention."""
    logger = DecisionLogger(tmp_path)
    logger.start_session()

    assert logger.current_session_file is not None
    filename = logger.current_session_file.name

    # Should match pattern: session_YYYYMMDD_HHMMSS.jsonl
    assert filename.startswith("session_")
    assert filename.endswith(".jsonl")
    assert len(filename) == len("session_20251012_143210.jsonl")
