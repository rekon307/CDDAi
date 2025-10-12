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
