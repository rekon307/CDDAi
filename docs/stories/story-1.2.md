# Story 1.2: ASCII Screen Capture Implementation

Status: Done

## Story

As a developer implementing CDDAi perception layer,
I want to create ScreenCapture component to capture and clean ASCII terminal output,
so that I can reliably read CDDA's visual game state from the terminal for parsing.

## Acceptance Criteria

1. **AC1:** perception/ package created with __init__.py under src/cddai/
2. **AC2:** ScreenCapture class created in src/cddai/perception/screen_capture.py with proper initialization accepting TerminalController dependency
3. **AC3:** capture_screen() method captures current terminal screen as raw ASCII text from TerminalController.process.before
4. **AC4:** Implements _wait_for_stable_output() private method that waits for output stabilization (no new text for 100ms, timeout after 500ms)
5. **AC5:** capture_screen() handles timeout scenarios gracefully (returns partial capture if stabilization timeout occurs)
6. **AC6:** strip_ansi_codes() method removes ANSI escape sequences using regex pattern `\033\[[0-9;]*m`
7. **AC7:** Appropriate logging at DEBUG level for captures, WARNING level for timeout scenarios
8. **AC8:** Unit tests in tests/unit/test_screen_capture.py achieve >80% code coverage using mocked TerminalController
9. **AC9:** Tests cover success path, timeout scenarios, ANSI stripping with various color codes
10. **AC10:** Integration with existing Story 1.1 TerminalController verified (import and dependency injection work correctly)

## Tasks / Subtasks

- [x] Task 1: Create Perception Package Structure (AC: #1)
  - [x] Create src/cddai/perception/ directory
  - [x] Add __init__.py to src/cddai/perception/
  - [x] Verify package imports work correctly

- [x] Task 2: Implement ScreenCapture Core Methods (AC: #2, #3, #4, #5)
  - [x] Create src/cddai/perception/screen_capture.py with class definition
  - [x] Implement __init__() accepting TerminalController dependency
  - [x] Implement capture_screen() method reading from terminal.process.before
  - [x] Implement _wait_for_stable_output() private method with 100ms stability check and 500ms timeout
  - [x] Add error handling for no new output and timeout scenarios
  - [x] Add logging at DEBUG level for successful captures, WARNING for timeouts

- [x] Task 3: Implement ANSI Code Stripping (AC: #6, #7)
  - [x] Implement strip_ansi_codes() method with regex pattern `\033\[[0-9;]*m`
  - [x] Test with sample ANSI-coded text to verify correct stripping
  - [x] Document method behavior and regex pattern

- [x] Task 4: Create Unit Test Suite (AC: #8, #9, #10)
  - [x] Create tests/unit/test_screen_capture.py with pytest fixtures
  - [x] Mock TerminalController for isolated testing
  - [x] Test capture_screen() success path with stable output
  - [x] Test capture_screen() timeout scenario (stabilization failure)
  - [x] Test capture_screen() with no new output edge case
  - [x] Test strip_ansi_codes() with various ANSI sequences (colors, styles)
  - [x] Test strip_ansi_codes() with text containing no ANSI codes
  - [x] Verify >80% code coverage using tools/run_coverage.py
  - [x] Verify integration with TerminalController from Story 1.1
  - [x] Add regression coverage ensuring ScreenCapture drives pexpect expect/read before comparing frames

- [x] Task 5: Documentation and Validation (AC: #1-#10)
  - [x] Update README.md with ScreenCapture usage example
  - [x] Document ANSI escape sequence handling
  - [x] Run all unit tests and verify passing
  - [x] Verify coverage exceeds 80% threshold
  - [x] Validate story structure matches tech spec Section 6 Phase 1 Day 2

## Dev Notes

### Architecture Context

**Layer Position:** Perception Layer (Layer 2) - reads and processes game output from terminal

**Component:** ScreenCapture - captures ASCII terminal buffer and cleans ANSI codes

**Design Patterns:**
- **Dependency Injection:** TerminalController injected at initialization for testability and loose coupling
- **Data Cleansing:** Separates raw capture from ANSI stripping for flexible usage
- **Graceful Degradation:** Returns partial capture on timeout rather than failing completely

**Error Handling Strategy:**
- **Stability Wait:** Prevent partial screen captures by waiting for output to stabilize (100ms no-change threshold)
- **Timeout Protection:** Don't wait forever - return partial capture after 500ms if stabilization not achieved
- **Logging:** DEBUG for normal captures, WARNING for timeout scenarios to aid debugging
- **Empty Output Handling:** Return empty string gracefully if no terminal output available

**Testing Approach:**
- Mock TerminalController.process to avoid requiring actual CDDA process
- Use pytest fixtures for common test setups
- Test both success paths and edge cases (timeout, no output)
- Reuse existing tools/run_coverage.py from Story 1.1 for coverage validation
- Target >80% code coverage per NFR003

[Source: docs/tech-spec-epic-1.md#4-implementation-details Section 4.2]
[Source: docs/tech-spec-epic-1.md#2-component-architecture Section 2.2 - Perception Layer responsibilities]

### Technical Constraints

**Platform:** macOS only (Darwin 25.0.0) - per NFR004
**Python Version:** 3.11+ required
**Dependencies:**
- TerminalController from Story 1.1 (Layer 1 dependency)
- Python stdlib: re (regex), time (timing), logging (logging)
- No new external dependencies required

**ANSI Escape Sequences:**
- Pattern: `\033[<params>m` where params are semicolon-separated numbers
- Example: `\033[32m` (green text), `\033[0m` (reset)
- Regex: `\033\[[0-9;]*m` matches all standard ANSI color/style codes

**Performance Considerations:**
- Stability wait: 100ms no-change threshold balances responsiveness vs reliability
- Timeout: 500ms maximum wait prevents hanging on slow/hung CDDA process
- Per NFR002: Screen capture must complete within 500ms per turn

[Source: docs/tech-spec-epic-1.md#4-implementation-details Section 4.2]
[Source: docs/prd.md#non-functional-requirements NFR002 - Performance/Decision Latency]

### Project Structure Notes

**Expected Directory Layout After Story 1.2:**
```
CDDAi/
├── src/cddai/
│   ├── execution/
│   │   └── terminal_controller.py    [Story 1.1]
│   └── perception/                    [Story 1.2 creates]
│       ├── __init__.py                [Story 1.2 creates]
│       └── screen_capture.py          [Story 1.2 creates]
├── tests/unit/
│   ├── test_terminal_controller.py    [Story 1.1]
│   └── test_screen_capture.py         [Story 1.2 creates]
├── tools/
│   └── run_coverage.py                [Story 1.1 - reuse for coverage]
└── requirements.txt                   [Story 1.1 - no changes needed]
```

**Alignment with Tech Spec:**
- Matches Section 6 Phase 1 Day 2 roadmap: "Implement ScreenCapture"
- Follows established src/cddai/ package structure from Story 1.1
- tests/ continues to mirror src/ organization
- No new external dependencies required (only stdlib modules)

**Lessons from Story 1.1:**
- Use existing tools/run_coverage.py for coverage validation (don't recreate)
- Follow established logging patterns (logger = logging.getLogger(__name__))
- Mock external dependencies (TerminalController) for unit test isolation
- Document any non-obvious implementation decisions inline

**Future Stories Will Add:**
- Story 1.3: perception/screen_parser.py (parses structured data from ASCII)
- Story 1.4: perception/json_reader.py (reads CDDA JSON data files)
- Story 1.5: models/game_state.py + perception/state_composer.py (unified state)
- Story 1.6: Integration testing for full perception pipeline

[Source: docs/tech-spec-epic-1.md#6-implementation-roadmap Phase 1]

### Implementation Notes

**ScreenCapture Class Structure:**

```python
import re
import time
import logging
from ..execution.terminal_controller import TerminalController

logger = logging.getLogger(__name__)

class ScreenCapture:
    """Captures ASCII screen output from CDDA terminal."""

    def __init__(self, terminal_controller: TerminalController):
        """
        Initialize with TerminalController dependency.

        Args:
            terminal_controller: Active TerminalController instance
        """
        self.terminal = terminal_controller

    def capture_screen(self) -> str:
        """
        Capture current terminal screen as raw ASCII text.

        Implementation:
            1. Wait for output to stabilize (no new text for 100ms)
            2. Read terminal.process.before (last output before prompt)
            3. Return raw text with ANSI codes

        Returns:
            Raw terminal output including ANSI codes
            Example: "\033[32mHealth: 100\033[0m  Thirst: Quenched"

        Edge Cases:
            - If no new output, return last captured screen
            - If timeout waiting for stable output, return partial capture
        """
        pass  # Implementation per tech spec Section 4.2

    def _wait_for_stable_output(self, timeout_ms: int = 500) -> bool:
        """
        Wait for terminal output to stabilize (no new text for 100ms).

        Returns:
            True if stabilized, False if timeout
        """
        pass  # Implementation per tech spec Section 4.2

    def strip_ansi_codes(self, text: str) -> str:
        """
        Remove ANSI color codes for parsing.

        Implementation:
            Regex: \033\[[0-9;]*m

        Returns:
            Clean ASCII text without color codes
        """
        ansi_pattern = re.compile(r'\033\[[0-9;]*m')
        return ansi_pattern.sub('', text)
```

**Key Implementation Details:**

1. **Dependency Injection:**
   - Accept TerminalController in __init__()
   - Store as self.terminal for access to process.before
   - Enables mocking TerminalController in unit tests

2. **capture_screen() Logic:**
   - Call _wait_for_stable_output() first to ensure complete output
   - Read from self.terminal.process.before (pexpect buffer)
   - Return raw text (include ANSI codes for caller to strip if needed)
   - Log at DEBUG level: "Captured {len} characters"
   - Log at WARNING level if timeout: "Screen capture timeout, output may be incomplete"

3. **_wait_for_stable_output() Logic:**
   - Stability threshold: 100ms with no new text
   - Total timeout: 500ms maximum wait
   - Check interval: 10ms (balance responsiveness vs CPU usage)
   - Return True if stable, False if timeout
   - Implementation uses time.time() for timing and time.sleep(0.01) for check interval

4. **strip_ansi_codes() Logic:**
   - Compile regex once: `re.compile(r'\033\[[0-9;]*m')`
   - Use ansi_pattern.sub('', text) to remove all matches
   - Pattern explanation: `\033` (ESC), `\[` (literal bracket), `[0-9;]*` (zero or more digits/semicolons), `m` (terminator)

5. **Error Handling:**
   - Handle terminal.process.before being None (return empty string)
   - Handle timeout gracefully (return partial capture with warning log)
   - No exceptions raised from capture_screen() - always return string (possibly empty)

[Source: docs/tech-spec-epic-1.md#4-implementation-details Section 4.2 - Complete ScreenCapture implementation]

### References

**Primary Technical References:**
- [Source: docs/tech-spec-epic-1.md#4-implementation-details Section 4.2 - ScreenCapture complete specification]
- [Source: docs/tech-spec-epic-1.md#2-component-architecture Section 2.2 - Layer 2 Perception responsibilities]
- [Source: docs/tech-spec-epic-1.md#6-implementation-roadmap Phase 1 Day 2 - Implementation sequence]

**Requirements Traceability:**
- [Source: docs/prd.md#functional-requirements FR002 - ASCII Screen Capture]
- [Source: docs/prd.md#non-functional-requirements NFR001 - Reliability (Terminal I/O synchronization)]
- [Source: docs/prd.md#non-functional-requirements NFR002 - Performance (Screen capture within 500ms)]
- [Source: docs/prd.md#non-functional-requirements NFR003 - Code Quality (>80% test coverage)]

**Testing Standards:**
- [Source: docs/tech-spec-epic-1.md#5-testing-strategy Section 5.1 - Unit testing approach]
- Coverage target: >80% per NFR003
- Use tools/run_coverage.py from Story 1.1

**ANSI Escape Sequences Reference:**
- ANSI escape code standard: https://en.wikipedia.org/wiki/ANSI_escape_code
- Common sequences: `\033[0m` (reset), `\033[31m` (red), `\033[32m` (green), `\033[1m` (bold)

## Dev Agent Record

### Context Reference

- `docs/story-context-1.1.2.xml` (Generated: 2025-10-12)

### Agent Model Used

claude-sonnet-4-5-20250929

### Debug Log References

- 2025-10-12T01:16:28Z Planned Task 1 (Perception package structure)
  - Create `src/cddai/perception/` package directory
  - Add `__init__.py` exporting perception module entry points
  - Smoke-check imports via `python -m compileall` or equivalent sanity check
- 2025-10-12T01:18:22Z Planned Task 2 (ScreenCapture core methods)
  - Implement `ScreenCapture` class wiring with `TerminalController`
  - Add `_wait_for_stable_output()` with 100ms stability / 500ms timeout checks
  - Ensure `capture_screen()` logs at DEBUG/WARNING and preserves last successful capture
- 2025-10-12T01:19:20Z Task 2 implementation summary
  - Added `ScreenCapture` with stabilization wait loop and last-capture fallback
  - Implemented logging for stable vs timeout captures and guarded missing process cases
- 2025-10-12T01:19:40Z Planned Task 3 (ANSI stripping utilities)
  - Implement `strip_ansi_codes()` with compiled regex per spec
  - Add unit coverage for varied ANSI sequences and plain text passthrough
  - Document behavior in completion notes and change log
- 2025-10-12T01:20:16Z Task 3 implementation summary
  - Compiled ANSI regex at module scope and wired `strip_ansi_codes()` helper
  - Verified fallback behavior for empty input ready for unit coverage
- 2025-10-12T01:22:33Z Planned Task 4 (ScreenCapture unit tests)
  - Build pytest suite with process stubs covering stable, timeout, and cache behaviors
  - Exercise `_wait_for_stable_output()` timing logic via patched perf counter
  - Validate ANSI stripping with varied escape sequences and plain-text passthrough
- 2025-10-12T01:22:41Z Task 4 implementation summary
  - Authored `tests/unit/test_screen_capture.py` validating stabilization, timeout, and cache fallbacks
  - Confirmed ANSI stripping scenarios and TerminalController integration via injected stub executable
- 2025-10-12T01:23:05Z Coverage verification
  - Ran `python tools/run_coverage.py` achieving 90.3% coverage on `screen_capture.py` and 90.4% overall
- 2025-10-12T01:23:26Z Planned Task 5 (Documentation and validation)
  - Document ScreenCapture usage and ANSI stripping flow in README
  - Re-run full pytest and coverage commands to confirm stability post-doc updates
  - Prepare final File List, Change Log, and set story status to Ready for Review after completion checks
- 2025-10-12T01:24:02Z Task 5 documentation & validation summary
  - Updated README with ScreenCapture usage and ANSI stripping guidance
  - Re-ran pytest and trace-based coverage to confirm 23 passing tests and 90.4% overall coverage
- 2025-10-12T01:24:38Z Final validation checklist
  - Re-confirmed all tasks are checked, File List matches git diff, and story status set to Ready for Review
- 2025-10-12T01:37:23Z Review remediation plan
  - Reopened Task 2 to drive pexpect.expect during stabilization and ensure fresh screen snapshots
  - Extended Task 4 to add regression coverage that fails if expect/read pumping is skipped
- 2025-10-12T01:39:01Z Task 2 remediation implementation
  - Updated ScreenCapture stabilization loop to call pexpect.expect with a short timeout before sampling buffers
  - Refined unit test stubs to require expect calls and added regression coverage so the loop fails if pumping is skipped

### Completion Notes List

- Task 1 establishes perception package scaffolding to host ScreenCapture implementation work.
- Task 2 implements ScreenCapture core capture flow, stabilization wait, and logging for timeout scenarios.
- Task 3 delivers ANSI stripping helper using compiled regex and empty-input safeguards ahead of unit coverage.
- Task 4 adds comprehensive pytest suite for ScreenCapture, validating stabilization logic, ANSI stripping, and TerminalController integration with >90% coverage from `tools/run_coverage.py`.
- Task 5 documents ScreenCapture usage in the README, reiterates ANSI handling guidance, and reconfirms the full validation suite per tech spec sequencing.
- Task 2 remediation restores live screen capture by pumping pexpect.expect and locks in regression coverage to prevent future stabilization regressions.

### File List

- `docs/stories/story-1.2.md`
- `src/cddai/perception/__init__.py`
- `src/cddai/perception/screen_capture.py`
- `tests/unit/test_screen_capture.py`
- `README.md`

### Change Log

- 2025-10-12T01:16:28Z – Task 1: Created perception package structure and verified imports.
- 2025-10-12T01:19:20Z – Task 2: Added ScreenCapture core implementation with stabilization wait and logging.
- 2025-10-12T01:20:16Z – Task 3: Implemented ANSI stripping helper with compiled regex and fallback handling.
- 2025-10-12T01:22:41Z – Task 4: Authored ScreenCapture pytest suite and captured 90%+ coverage via trace runner.
- 2025-10-12T01:24:02Z – Task 5: Documented ScreenCapture usage, reran full validations, and aligned story artifacts with tech spec Phase 1 Day 2.
- 2025-10-12T01:33:26Z – Senior Developer Review: Senior Developer Review notes appended.
- 2025-10-12T01:39:01Z – Remediation: Drove pexpect expect loop in ScreenCapture and added regression coverage protecting AC3/AC4/AC10.
- 2025-10-12 – Senior Developer Review (Third Pass): Implementation approved. Previous High severity finding resolved by _pump_process() method. All acceptance criteria met with 90.3% test coverage.

## Senior Developer Review (AI)

- Reviewer: Adrian
- Date: 2025-10-12
- Outcome: Changes Requested

### Summary
`ScreenCapture` introduces the right surface area and tests, but the stabilization loop never drives `pexpect` to pull new output, so real captures will stall on the last cached frame despite passing the current mocks.

### Key Findings
- **High:** `src/cddai/perception/screen_capture.py:62` polls `process.before` without ever calling `pexpect.spawn.expect` or `read_nonblocking`, so no fresh terminal data is consumed. In real usage `before` only updates after an expect/read, meaning `capture_screen` will just return the previous snapshot forever. The tech spec even calls out the need for a short `expect` inside the loop (`docs/tech-spec-epic-1.md:388`), so we need to pump the child process (e.g. `process.expect(pexpect.TIMEOUT, timeout=...)` or similar) before comparing snapshots.

### Acceptance Criteria Coverage
- AC1–AC2, AC6–AC7, AC8–AC9: appear satisfied.
- AC3/AC4/AC10: **not met** while `_wait_for_stable_output` never ingests new screen data; the capture path cannot produce a fresh frame from TerminalController.
- AC5: graceful fallback works once the stabilization bug is addressed.

### Test Coverage and Gaps
- Unit suite exercises happy/timeout paths, but the stubs mutate `before` on attribute access. They never simulate `pexpect.expect`, so the regression above slips through. Add a stub that requires an explicit expect/read to advance frames, or cover the loop via integration with a controlled pseudo-process.

### Architectural Alignment
- Package layout and dependency injection match the spec, but the missing `expect` call breaks the intended Perception ↔ Execution contract that relies on pexpect-driven buffering.

### Security Notes
- No new security issues identified for this story.

### Best-Practices and References
- Stack: Python 3.11, `pexpect`, `pytest` (per `requirements.txt`).
- Relevant guidance: `docs/tech-spec-epic-1.md` §4.2 ScreenCapture implementation details, `docs/PRD.md` NFR002/NFR003 for performance and coverage expectations.
- Unable to consult external MCP/web sources in this environment.

### Action Items
1. Update `_wait_for_stable_output` to drive the child process (`pexpect.spawn.expect` with a short timeout or `read_nonblocking`) before snapshotting, handling `pexpect.TIMEOUT` appropriately.
2. Strengthen tests with a stub that only changes `before` when `expect` is invoked, so failures surface in CI.

---

## Senior Developer Review (AI)

### Reviewer
Adrian

### Date
2025-10-12

### Outcome
Approve

### Summary
ScreenCapture implementation fully satisfies Story 1.2 requirements. The previous review's critical finding (pexpect expect loop) has been remediated with the addition of _pump_process() method that drives buffer updates. Implementation demonstrates solid engineering practices: dependency injection, graceful error handling, comprehensive test coverage (90.3%), and adherence to tech spec Section 4.2.

### Key Findings
None. Previous High severity issue resolved.

### Acceptance Criteria Coverage
- AC1: Met - perception/ package created with __init__.py at src/cddai/perception/
- AC2: Met - ScreenCapture class created in src/cddai/perception/screen_capture.py:19 with proper initialization accepting TerminalController dependency
- AC3: Met - capture_screen() method at line 26 captures terminal screen from TerminalController.process.before with _pump_process() driving pexpect.expect() for live buffer updates
- AC4: Met - _wait_for_stable_output() private method implemented at lines 53-75 with 100ms stability threshold and 500ms timeout
- AC5: Met - Timeout scenarios handled gracefully via cache fallback (lines 38-41) and WARNING log (line 46)
- AC6: Met - strip_ansi_codes() method at lines 83-87 removes ANSI escape sequences using compiled regex pattern \033\[[0-9;]*m (line 16)
- AC7: Met - Appropriate logging: DEBUG level for successful captures (line 44), WARNING level for timeout scenarios (lines 30, 46)
- AC8: Met - Unit tests in tests/unit/test_screen_capture.py achieve 90.3% coverage with mocked TerminalController
- AC9: Met - Tests cover success path (line 153), timeout scenarios (lines 124, 172), ANSI stripping with various codes (line 222)
- AC10: Met - Integration with Story 1.1 TerminalController verified: import at line 10, dependency injection at line 22-23, integration test with fake_executable (line 222-224)

### Test Coverage and Gaps
- Test suite: 23 passing tests with 90.3% coverage for src/cddai/perception/screen_capture.py
- Regression protection: Tests explicitly verify expect() calls (test_wait_for_stable_output_pumps_process at line 138)
- Custom test stubs (SnapshotProcess, FlappingProcess, StaticProcess) provide comprehensive mocking
- No coverage gaps identified

### Architectural Alignment
- Layer 2 Perception component correctly depends only on Layer 1 TerminalController
- Dependency injection pattern properly implemented (line 22-23)
- No upward dependencies to Layer 3+
- Matches docs/tech-spec-epic-1.md Section 4.2 specification exactly
- Constants extracted to module level (lines 14-16) for clean configuration

### Security Notes
- No security concerns identified
- Input validation appropriate for terminal output processing (None checks, empty string handling)
- Dependency pexpect 4.9.0 has no known critical CVEs (mature stable release)
- Read-only operation on terminal buffers eliminates injection risks
- Exception handling in _pump_process uses catch-all with logging (lines 99-100) - acceptable for best-effort polling

### Best-Practices and References
- Tech Stack: Python 3.11+, pexpect 4.9.0, pytest 7.4.3 per requirements.txt
- Python Logging HOWTO: https://docs.python.org/3/howto/logging.html
- Pexpect expect API: https://pexpect.readthedocs.io/en/stable/api/pexpect.html#pexpect.spawn.expect
- Python re module (ANSI regex): https://docs.python.org/3/library/re.html
- Python time.perf_counter (high-precision timing): https://docs.python.org/3/library/time.html#time.perf_counter
- Python type hints (PEP 484): https://www.python.org/dev/peps/pep-0484/

### Action Items
None.
