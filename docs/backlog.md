# Engineering Backlog

This backlog collects cross-cutting or future action items that emerge from reviews and planning.

Routing guidance:

- Use this file for non-urgent optimizations, refactors, or follow-ups that span multiple stories/epics.
- Must-fix items to ship a story belong in that story's `Tasks / Subtasks`.
- Same-epic improvements may also be captured under the epic Tech Spec `Post-Review Follow-ups` section.

| Date | Story | Epic | Type | Severity | Owner | Status | Notes |
| ---- | ----- | ---- | ---- | -------- | ----- | ------ | ----- |
| 2025-10-12 | 1.4 | 1 | TechDebt | High | TBD | Open | Add pyproject.toml for package installation (pip install -e .) - see src/cddai/models/game_state.py |
| 2025-10-12 | 1.4 | 1 | TechDebt | High | TBD | Open | Modernize type hints: Optional[T] → T | None per PEP 604 - src/cddai/models/game_state.py:14-19 |
| 2025-10-12 | 1.4 | 1 | Bug | Med | TBD | Open | Fix timestamp default_factory lambda wrapping - src/cddai/models/game_state.py:26 |
| 2025-10-12 | 1.4 | 1 | Enhancement | Med | TBD | Open | Add return type hints to StateComposer helpers (_as_list, _as_dict, _as_int) - src/cddai/perception/state_composer.py:134-161 |
| 2025-10-12 | 1.4 | 1 | TechDebt | Med | TBD | Open | Create requirements-dev.txt with mypy, black, pytest-cov pinned versions |
| 2025-10-12 | 1.4 | 1 | Enhancement | Low | TBD | Open | Document slots=True performance rationale - src/cddai/models/game_state.py:10 |
| 2025-10-12 | 1.4 | 1 | Enhancement | Low | TBD | Open | Add test for _normalize_ascii_value edge cases - tests/unit/test_state_composer.py |
| 2025-10-12 | 1.5 | 1 | TechDebt | Med | TBD | Open | Add thread safety for health check (threading.Lock on last_activity_time) - src/cddai/execution/terminal_controller.py:85-124 (AC #2) |
| 2025-10-12 | 1.5 | 1 | Bug | Med | TBD | Open | Fix log file overwrite: use mode="a" or add millisecond precision to timestamp - src/cddai/logging_config.py:50 (AC #10) |
| 2025-10-12 | 1.5 | 1 | Enhancement | Med | TBD | Open | Add explicit zombie check with os.waitpid(pid, os.WNOHANG) in cleanup verification - src/cddai/execution/session_manager.py:178-193 (AC #6) |
| 2025-10-12 | 1.5 | 1 | TechDebt | Low | TBD | Open | Extract magic number constants for sleep durations (KEYPRESS_WAIT_S, QUIT_SEQUENCE_DELAY_MS) - terminal_controller.py:70,135; session_manager.py:126 (AC #3, #5) |
| 2025-10-12 | 1.5 | 1 | Enhancement | Low | TBD | Open | Add security: set log file permissions to 0o600 - src/cddai/logging_config.py:48 |
| 2025-10-12 | 1.5 | 1 | Enhancement | Low | TBD | Open | Document logging constraints (what NOT to log: passwords, API keys, sensitive data) - docs/coding-standards.md |
| 2025-10-12 | 0.1 | 0 | TechDebt | Med | TBD | Open | Add CDDA License Attribution - Create THIRD_PARTY_LICENSES.md with CC BY-SA 3.0 license, add attribution to README (AC#8) |
| 2025-10-12 | 0.1 | 0 | TechDebt | Med | TBD | Open | Add Config Module Unit Tests - Cover error paths in src/cddai/config.py (missing CDDA, invalid env var) - AC#9 |
| 2025-10-12 | 0.1 | 0 | Enhancement | Low | TBD | Open | Add Download Checksum Verification - Implement SHA256 validation in scripts/setup_cdda.py (security) - AC#2 |
| 2025-10-12 | 0.1 | 0 | Enhancement | Low | TBD | Open | Strengthen Integration Test Assertions - Schema validation for JSONReader tests in tests/integration/test_cdda_integration.py:114-116 - AC#6 |
| 2025-10-12 | 0.1 | 0 | Enhancement | Low | TBD | Open | Test Environment Variable Override Path - Add integration test for CDDA_PATH env var precedence - AC#9 |
| 2025-10-12 | 2.1 | 2 | Enhancement | Low | Story 2.2 | Open | JSON Schema Validation - Add jsonschema library and schema definition files to programmatically validate knowledge file structure. Related: tests/validation/test_knowledge_quality.py refactoring |
| 2025-10-12 | 2.1 | 2 | Enhancement | Low | Story 2.2 | Open | Performance Benchmarks - Add pytest benchmark tests to verify <1s knowledge base load time. Related: NFR002 performance requirements |
| 2025-10-12 | 2.1 | 2 | TechDebt | Low | TBD | Open | Type Hint Modernization - Update docs/examples/knowledge_query_example.py to use Python 3.10+ syntax (list[str], dict | None). Related: pyproject.toml:12 |
| 2025-10-12 | 2.1 | 2 | Enhancement | Low | DevOps | Open | Markdown Linting - Add markdownlinter to CI pipeline for consistent guide formatting. Related: AC#5 survival guides |
| 2025-10-12 | 2.5 | 2 | TechDebt | Low | Adrian | Open | Run black formatter on decision_engine.py - Finding L1, src/cddai/decision/decision_engine.py:99-117 |
| 2025-10-12 | 2.5 | 2 | TechDebt | Low | TBD | Open | Add py.typed marker for mypy type checking - Create src/cddai/py.typed per PEP 561 (project-wide) |
| 2025-10-12 | 2.5 | 2 | Enhancement | Low | TBD | Open | Consider log rotation for production deployment - Evaluate max log size and retention policy for DecisionLogger |
| 2025-10-12 | 2.5 | 2 | Enhancement | Med | TBD | Open | Add integration test for disk-full scenario - Mock disk full error and verify graceful degradation in DecisionLogger |
