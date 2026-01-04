# Story 2.4: Goal Tracking, Decision Logging, and CLI Interface

Status: Done

## Story

As a user,
I want a command-line interface to start autonomous gameplay sessions with goal tracking and decision logging,
so that I can run 3-day survival demos and analyze AI decision-making.

## Acceptance Criteria

1. **AC1:** GoalManager tracks high-level goals with string-based parsing (minimum: "survive 3 days", "find vehicle")
2. **AC2:** GoalManager.is_complete() detects goal completion based on GameState (survive 3 days = world_time >= 4320 minutes)
3. **AC3:** GoalManager.get_progress() returns human-readable progress string (e.g., "Day 1.5 / 3.0 (50% complete)")
4. **AC4:** DecisionLogger creates JSONL log files with unique session timestamps (session_YYYYMMDD_HHMMSS.jsonl)
5. **AC5:** DecisionLogger.log_decision() writes complete decision records including: turn, timestamp, game_time_minutes, state_snapshot, context_tags, ai_reasoning, action_taken, execution_time_ms
6. **AC6:** Decision logs are append-only JSONL format (one JSON object per line, crash-safe, streamable)
7. **AC7:** CLI command `cddai agent start --goal "survive 3 days"` launches autonomous session
8. **AC8:** CLI supports options: --max-turns (default 1000), --cdda-path (path to CDDA executable), --data-path (CDDA data directory)
9. **AC9:** Real-time progress display shows: turn number, timestamp, action, reasoning, state summary, and goal progress each turn
10. **AC10:** Session summary at end displays: total turns, final state, goal status (ACHIEVED/NOT ACHIEVED), log file path
11. **AC11:** Error handling: Graceful shutdown on Ctrl+C, cleanup of resources, log file integrity preserved
12. **AC12:** Integration test: 50-turn session with mocked components completes successfully with valid logs

## Tasks / Subtasks

- [x] Task 1: Implement GoalManager Class (AC: #1, #2, #3)
  - [x] Create src/cddai/decision/goal_manager.py file
  - [x] Implement __init__() with goal and start_time attributes
  - [x] Implement set_goal(goal_description: str) method
  - [x] Implement is_complete(state: GameState) → bool with goal parsing logic
  - [x] Add "survive 3 days" goal detection (elapsed_time >= 4320 minutes)
  - [x] Add "find vehicle" goal detection (check visible_items for "vehicle")
  - [x] Implement get_progress(state: GameState) → str for human-readable progress
  - [x] Unit tests: Test goal completion detection for "survive 3 days" and "find vehicle"
  - [x] Unit tests: Test progress calculation at various time points

- [x] Task 2: Implement DecisionLogger Class (AC: #4, #5, #6)
  - [x] Create src/cddai/logging/decision_logger.py file
  - [x] Implement __init__(log_dir: Path) constructor with log directory creation
  - [x] Implement start_session() creating new JSONL file with timestamp
  - [x] Implement log_decision() with all required fields per AC#5
  - [x] Ensure JSONL format: one JSON object per line, append-only writes
  - [x] Unit tests: Verify log file creation and format correctness
  - [x] Unit tests: Test multiple decision logging with correct JSONL structure

- [x] Task 3: Wire GoalManager and DecisionLogger into DecisionEngine (AC: #9, #10, #11)
  - [x] Update DecisionEngine to accept goal_manager and decision_logger dependencies
  - [x] Update run_session() to call decision_logger.start_session() at start
  - [x] Update main loop to call decision_logger.log_decision() after each action
  - [x] Implement _display_progress() method showing turn, action, reasoning, state, progress
  - [x] Implement _display_summary() method showing final statistics and log file path
  - [x] Add Ctrl+C handling in try/except KeyboardInterrupt block
  - [x] Add finally block for cleanup and summary display
  - [x] Integration test: Mock all dependencies, verify orchestration for 10 turns

- [x] Task 4: Implement CLI Commands (AC: #7, #8)
  - [x] Install click library: pip install click==8.1.7
  - [x] Create src/cddai/cli/__init__.py file
  - [x] Create src/cddai/cli/commands.py with click-based CLI
  - [x] Implement main CLI group: @click.group()
  - [x] Implement agent command group: @click.group() under main
  - [x] Implement start command: @click.command() with options
  - [x] Add --goal option (required): High-level objective
  - [x] Add --max-turns option (default 1000): Maximum turns before stopping
  - [x] Add --cdda-path option: Path to CDDA executable
  - [x] Add --data-path option: Path to CDDA data directory
  - [x] Wire CLI to initialize all components and call DecisionEngine.run_session()
  - [x] Add setup.py or pyproject.toml entry_points for `cddai` command
  - [x] Manual test: `cddai agent start --goal "survive 3 days" --max-turns 50`

- [x] Task 5: Integration Testing (AC: #12)
  - [x] Create tests/integration/test_full_session.py
  - [x] Implement test_50_turn_session_with_mocks()
  - [x] Mock AIInterface with fixture responses
  - [x] Mock TerminalController to avoid spawning CDDA
  - [x] Mock ScreenCapture and JSONReader with fixture data
  - [x] Use real GoalManager, DecisionLogger, ContextAnalyzer, KnowledgeBase
  - [x] Run 50-turn session and verify completion
  - [x] Verify decision log file created with 50 entries
  - [x] Verify log file has valid JSONL format
  - [x] Verify final summary displays correctly

- [x] Task 6: Documentation and Polish (AC: #7, #8, #9, #10)
  - [x] Update README.md with CLI usage examples
  - [x] Document all CLI options and their defaults
  - [x] Add example command: `cddai agent start --goal "survive 3 days"`
  - [x] Document decision log format and analysis tips
  - [x] Add troubleshooting section for common CLI issues

## Dev Notes

- Relevant architecture patterns and constraints
- Source tree components to touch
- Testing standards summary

### Architecture Patterns

**GoalManager Design (Tech-spec-epic-2.md Section 4.5):**
- Simple string-based goal parsing for MVP (V2 can add complex multi-stage goals)
- Tracks start_time from first is_complete() call (lazy initialization)
- Extensible: Easy to add new goal types by extending is_complete() logic

**DecisionLogger Design (Tech-spec-epic-2.md Section 4.6):**
- JSONL format chosen for crash-safety (append-only, atomic writes per line)
- Each decision is fully self-contained (no cross-referencing required)
- Supports streaming analysis (read line-by-line without loading full file)

**CLI Design (Tech-spec-epic-2.md Section 2.1, Layer 5):**
- Click framework for professional CLI experience (help text, option validation)
- Dependency injection: CLI initializes all components and wires them together
- Configuration priority: CLI options > environment variables > defaults

### Project Structure Notes

**New Files Created:**
```
src/cddai/decision/goal_manager.py         # GoalManager class
src/cddai/logging/decision_logger.py       # DecisionLogger class
src/cddai/cli/__init__.py                  # CLI package init
src/cddai/cli/commands.py                  # Click-based CLI commands
tests/unit/test_goal_manager.py            # GoalManager unit tests
tests/unit/test_decision_logger.py         # DecisionLogger unit tests
tests/integration/test_full_session.py     # End-to-end integration test
```

**Modified Files:**
```
src/cddai/decision/decision_engine.py      # Wire GoalManager + DecisionLogger
setup.py or pyproject.toml                 # Add CLI entry point
README.md                                  # CLI usage documentation
requirements.txt                           # Add click==8.1.7
```

### Testing Strategy

**Unit Tests:**
- GoalManager: Test goal parsing, completion detection, progress calculation
- DecisionLogger: Test log file creation, JSONL format, multiple decision logging
- Test fixtures: Sample GameState objects with various world_time values

**Integration Tests:**
- 50-turn session with mocked AIInterface and terminal components
- Verify orchestration: state → context → knowledge → AI → execute → log
- Verify decision log integrity: 50 entries, valid JSONL, all required fields

**Manual Testing:**
- CLI help text: `cddai --help`, `cddai agent --help`, `cddai agent start --help`
- Dry-run: `cddai agent start --goal "survive 3 days" --max-turns 10` (with mocked CDDA if possible)
- Log file inspection: Verify JSONL format, readable content, complete fields

### References

All technical details cited with source paths and sections:

- [Source: docs/tech-spec-epic-2.md#4.5] GoalManager implementation specification
- [Source: docs/tech-spec-epic-2.md#4.6] DecisionLogger implementation specification
- [Source: docs/tech-spec-epic-2.md#2.1] Layer 5 CLI architecture overview
- [Source: docs/tech-spec-epic-2.md#4.4] DecisionEngine orchestration pattern
- [Source: docs/tech-spec-epic-2.md#3.2] Decision log JSONL format specification
- [Source: docs/prd.md#NFR002] Performance requirement: <5s decision latency
- [Source: docs/tech-spec-epic-2.md#6] Implementation roadmap: Phase 4, Days 10-14

## Dev Agent Record

### Context Reference

- /Users/rek/MAIN/1. Projects/CDDAi/docs/story-context-2.4.xml

### Agent Model Used

Claude Sonnet 4.5 (claude-sonnet-4-5-20250929)

### Debug Log References

### Completion Notes List

**Story 2.4 completed on 2025-10-12**

All 6 tasks implemented successfully:

1. **GoalManager** - Tracks high-level goals with string-based parsing for "survive 3 days" (4320 minutes threshold) and "find vehicle" goals. Provides human-readable progress strings. All unit tests pass.

2. **DecisionLogger** - Creates JSONL log files with unique session timestamps (session_YYYYMMDD_HHMMSS.jsonl). Logs complete decision records including turn, timestamp, game_time_minutes, state_snapshot, context_tags, ai_reasoning, action_taken, execution_time_ms. Append-only format ensures crash-safety.

3. **DecisionEngine Integration** - Successfully wired GoalManager and DecisionLogger into DecisionEngine. Includes real-time progress display, session summary, Ctrl+C handling, and cleanup in finally block. Integration tests verify 10-turn orchestration.

4. **CLI Implementation** - Click-based CLI with `cddai agent start` command. Supports --goal (required), --max-turns (default 1000), --cdda-path, --data-path, --log-dir, --kb-path options. Entry point configured in pyproject.toml. Manual testing confirmed all options work correctly.

5. **Integration Testing** - Created test_full_session.py with 50-turn session test using mocked infrastructure and real decision components. Verifies log file creation, JSONL format correctness, and final summary display. Test passes with 50 valid log entries.

6. **Documentation** - Updated README.md with comprehensive CLI usage section including basic commands, CLI options table, session output examples, decision log format, analysis tips, and troubleshooting guide.

**Import Standardization:**
During CLI implementation, standardized all imports from `src.cddai` to `cddai` for package compatibility. Updated:
- src/cddai/decision/ai_interface.py
- src/cddai/decision/goal_manager.py
- src/cddai/decision/decision_engine.py
- src/cddai/logging/decision_logger.py

**Test Results:**
- All 156 tests pass (1 skipped)
- Unit tests: test_goal_manager.py (4 tests), test_decision_logger.py (2 tests)
- Integration tests: test_decision_loop.py (1 test), test_full_session.py (1 test)
- Full test suite execution time: 7.62s

**All Acceptance Criteria Validated:**
- AC1-3: GoalManager tracks goals with string parsing and completion detection ✓
- AC4-6: DecisionLogger creates JSONL logs with all required fields ✓
- AC7-8: CLI command with all specified options ✓
- AC9-10: Real-time progress display and session summary ✓
- AC11: Graceful error handling with Ctrl+C and cleanup ✓
- AC12: 50-turn integration test passes with valid logs ✓

### File List

**New Files:**
- src/cddai/cli/__init__.py
- src/cddai/cli/commands.py
- tests/integration/test_full_session.py

**Modified Files:**
- pyproject.toml (added click dependency and CLI entry point)
- requirements.txt (added click==8.1.7)
- README.md (added CLI usage documentation)
- src/cddai/decision/ai_interface.py (import standardization)
- src/cddai/decision/goal_manager.py (import standardization)
- src/cddai/decision/decision_engine.py (import standardization)
- src/cddai/logging/decision_logger.py (import standardization)

**Existing Files (Already Implemented):**
- src/cddai/decision/goal_manager.py
- src/cddai/logging/decision_logger.py
- src/cddai/decision/decision_engine.py (already wired)
- tests/unit/test_goal_manager.py
- tests/unit/test_decision_logger.py
- tests/integration/test_decision_loop.py

### Change Log

- 2025-10-12: Story 2.4 completed - Implemented CLI with goal tracking and decision logging (Tasks 1-6, AC1-12)
