# Story 0.1: CDDA Distribution Management

Status: Not Started

## Story

As a developer building the CDDAi AI agent,
I want CDDA bundled and managed within the project repository,
so that I can run and test with real CDDA data without external dependencies or version inconsistencies.

## Acceptance Criteria

1. **AC1:** CDDA integrated into project via git submodule at `cdda/` directory, pinned to stable version (0.G or latest)
2. **AC2:** Automated setup script (`scripts/setup_cdda.py` or `.sh`) downloads/initializes CDDA with one command
3. **AC3:** Default CDDA path updated throughout codebase to use `{project-root}/cdda/` instead of external installation paths
4. **AC4:** All existing unit tests updated to use real CDDA executable (remove pexpect mocks where applicable)
5. **AC5:** Integration test added that spawns real CDDA process and validates it runs successfully
6. **AC6:** JSONReader tests updated to use real CDDA data files from `cdda/data/json/`
7. **AC7:** `.gitignore` configured to exclude CDDA build artifacts but include submodule reference
8. **AC8:** README updated with single-command setup instructions and CDDA license attribution
9. **AC9:** Configuration file or environment variable defines CDDA path with sane default (`{project-root}/cdda/`)
10. **AC10:** Validation script verifies CDDA installation is complete and executable

## Tasks / Subtasks

- [ ] Task 1: Integrate CDDA Repository (AC: #1, #7)
  - [ ] Add CDDA as git submodule: `git submodule add https://github.com/CleverRaven/Cataclysm-DDA.git cdda`
  - [ ] Pin to stable release tag (e.g., `0.G` or latest stable from https://github.com/CleverRaven/Cataclysm-DDA/releases)
  - [ ] Document submodule initialization in README
  - [ ] Update `.gitignore` to exclude `cdda/build/`, `cdda/*.o`, `cdda/cataclysm-tiles` (binaries)
  - [ ] Keep `.gitmodules` tracked for submodule reference

- [ ] Task 2: Create Automated Setup Script (AC: #2, #10)
  - [ ] Create `scripts/setup_cdda.py` with automated setup workflow
  - [ ] Detect platform (macOS, Linux) and download appropriate pre-built binary OR
  - [ ] Build from source using CDDA's build system (make/cmake)
  - [ ] Validate CDDA executable exists and is runnable after setup
  - [ ] Add `--force` flag to re-download/rebuild if needed
  - [ ] Include progress indicators for download/build steps
  - [ ] Create `scripts/validate_cdda.py` to verify installation completeness

- [ ] Task 3: Update Default CDDA Paths (AC: #3, #9)
  - [ ] Create `config.py` or update existing config with `CDDA_PATH` default
  - [ ] Set default: `CDDA_PATH = Path(__file__).parent / "cdda" / "cataclysm-tiles"`
  - [ ] Support environment variable override: `os.getenv("CDDA_PATH", default)`
  - [ ] Update TerminalController to use config default instead of requiring path parameter
  - [ ] Update SessionManager to use config default
  - [ ] Update README examples to reference project-local CDDA

- [ ] Task 4: Replace Mocks with Real CDDA Integration (AC: #4, #5)
  - [ ] Audit all unit tests for pexpect mocks
  - [ ] Identify tests that can run with real CDDA (process spawn, basic commands)
  - [ ] Update test fixtures to use real `{project-root}/cdda/cataclysm-tiles` path
  - [ ] Add integration test: `tests/integration/test_cdda_integration.py`
  - [ ] Test spawns real CDDA, sends keypress, captures output, closes cleanly
  - [ ] Add pytest marker `@pytest.mark.integration` for tests requiring CDDA
  - [ ] Keep some mocks for isolated unit tests (error conditions)
  - [ ] Document test categorization (unit vs integration) in testing guide

- [ ] Task 5: Update JSONReader for Real Data (AC: #6)
  - [ ] Update JSONReader default path to `{project-root}/cdda/data/`
  - [ ] Remove fixture JSON files in `tests/fixtures/sample_json/` (use real CDDA data)
  - [ ] Update JSONReader tests to read from `cdda/data/json/items/`, `cdda/data/json/recipes/`
  - [ ] Verify test coverage with real CDDA data files
  - [ ] Test edge cases: missing items, corrupted JSON (if any in CDDA)

- [ ] Task 6: Documentation and Attribution (AC: #8)
  - [ ] Update README with "Quick Start" section
  - [ ] Add one-command setup: `python scripts/setup_cdda.py`
  - [ ] Add CDDA license attribution (CC BY-SA 3.0) in README
  - [ ] Create THIRD_PARTY_LICENSES.md listing CDDA and its license
  - [ ] Document CDDA version pinned in project
  - [ ] Add troubleshooting section for setup issues

- [ ] Task 7: Validation and Testing
  - [ ] Run `python scripts/setup_cdda.py` on fresh clone
  - [ ] Verify CDDA executable created successfully
  - [ ] Run full test suite with real CDDA integration
  - [ ] Verify all integration tests pass
  - [ ] Test on clean environment (no external CDDA installation)
  - [ ] Document setup time and disk space requirements

## Dev Notes

Story 0.1 is **foundational infrastructure** that should have been completed before Epic 1. This story addresses a critical architectural gap: the project currently assumes CDDA is externally installed, but for a production AI agent, we need:

1. **Reproducibility**: Everyone gets the same CDDA version
2. **No external dependencies**: One-command setup
3. **Real testing**: Use actual CDDA data, not mocks
4. **Version control**: Pin CDDA version for consistency

### Architecture Context

**Layer Position:** Infrastructure (Layer 0) - Foundational dependency management

**Current Problem:**
- Tests use mocked pexpect (no real CDDA interaction)
- Documentation assumes user has CDDA installed externally
- No version control over CDDA (inconsistent behavior across environments)
- Cannot run/test AI agent without manual CDDA installation

**Solution:**
- Bundle CDDA as git submodule
- Provide automated setup script
- Default all paths to project-local CDDA
- Enable real end-to-end testing

**Design Decisions:**

1. **Git Submodule vs Vendoring**
   - **Chosen: Git Submodule**
   - Rationale: Keeps CDDA source separate, easier to update, respects CDDA's repository
   - Alternative considered: Download pre-built binaries (faster setup, but platform-specific)

2. **Build from Source vs Pre-built Binaries**
   - **Chosen: Platform detection + pre-built when available**
   - macOS: Download official release binary
   - Linux: Build from source (varies by distro)
   - Fallback: Always allow manual build

3. **CDDA Version Pinning**
   - **Chosen: Pin to stable tag (0.G or latest stable)**
   - Rationale: Ensures consistency, avoids experimental builds breaking AI agent
   - Can be updated manually by changing submodule tag

4. **Path Configuration**
   - **Chosen: Config default with environment variable override**
   - Default: `{project-root}/cdda/cataclysm-tiles`
   - Override: `export CDDA_PATH=/custom/path` for advanced users

### Technical Constraints

**Platform:** macOS primary (Darwin 25.0.0), Linux secondary support
**CDDA Version:** Pin to latest stable release (0.G or newer)
**Disk Space:** ~500MB for CDDA source + build artifacts
**Build Time:** 5-15 minutes (if building from source)

**Dependencies:**
- git (for submodule management)
- make/cmake (for building CDDA if not using pre-built)
- C++ compiler (clang on macOS, gcc on Linux) if building

**CDDA License:** CC BY-SA 3.0 (Creative Commons Attribution ShareAlike)
- Allows bundling and distribution
- Requires attribution (covered in Task 6)
- Must maintain same license for derivatives

### Project Structure After Story 0.1

```
CDDAi/
├── cdda/                          # CDDA git submodule (new)
│   ├── data/                      # CDDA game data
│   │   ├── json/
│   │   │   ├── items/             # Real item definitions
│   │   │   ├── recipes/           # Real crafting recipes
│   │   │   └── ...
│   ├── cataclysm-tiles            # CDDA executable (macOS)
│   └── ...                        # CDDA source code
├── scripts/                       # Project scripts (new)
│   ├── setup_cdda.py             # Automated CDDA setup
│   └── validate_cdda.py          # Verify CDDA installation
├── src/cddai/
│   ├── config.py                 # Configuration with CDDA_PATH default (new)
│   └── ...
├── tests/
│   ├── integration/              # Real CDDA integration tests (new)
│   │   └── test_cdda_integration.py
│   └── unit/                     # Unit tests (updated to use real CDDA)
├── .gitmodules                   # Git submodule config (new)
├── THIRD_PARTY_LICENSES.md       # CDDA license attribution (new)
└── README.md                     # Updated with setup instructions
```

### Testing Approach

**Unit Tests:**
- Keep mocks for pure error-condition tests (e.g., invalid paths, permission errors)
- Use real CDDA executable for process spawn/control tests
- Mark integration tests with `@pytest.mark.integration`

**Integration Tests:**
- New test suite: `tests/integration/test_cdda_integration.py`
- Test full workflow: spawn CDDA → send keypress → capture screen → close
- Verify no zombie processes after cleanup
- Test with real CDDA data files (JSON parsing)

**Setup Validation:**
- Script: `scripts/validate_cdda.py`
- Checks: executable exists, is executable, version matches expected
- Returns exit code 0 on success, 1 on failure (for CI/CD)

### Performance Considerations

**Setup Time:**
- Pre-built binary download: ~1-2 minutes (depends on network)
- Build from source: ~5-15 minutes (depends on CPU)
- One-time setup per environment

**Disk Space:**
- CDDA source: ~200MB
- CDDA build artifacts: ~300MB
- Total: ~500MB

**Test Execution:**
- Integration tests ~2-5x slower than mocked unit tests
- Acceptable tradeoff for real validation
- Run integration tests separately: `pytest -m integration`

### Migration Path from Epic 1

Since Epic 1 (Stories 1.1-1.5) is already complete with mocked tests:

1. **Preserve existing tests** (don't break what works)
2. **Add integration tests** (complement, don't replace)
3. **Update defaults** (CDDA path points to project-local)
4. **Mark test categories** (unit vs integration)

**Backward Compatibility:**
- Keep environment variable override for custom CDDA paths
- Document both approaches in README

### References

- [CDDA Official Site](https://cataclysmdda.org/)
- [CDDA GitHub Repository](https://github.com/CleverRaven/Cataclysm-DDA)
- [CDDA Releases](https://github.com/CleverRaven/Cataclysm-DDA/releases)
- [CDDA License: CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
- [Git Submodules Documentation](https://git-scm.com/book/en/v2/Git-Tools-Submodules)

### Open Questions / Decisions Needed

1. **CDDA Version:** Pin to `0.G` (stable) or track `master` (experimental)?
   - **Recommendation:** Pin to latest stable release tag for consistency

2. **Build Strategy:** Always build from source or download pre-built when available?
   - **Recommendation:** Platform detection - download pre-built for macOS, build for Linux

3. **Test Strategy:** Run integration tests by default or require explicit flag?
   - **Recommendation:** Separate pytest markers - unit tests by default, integration with `-m integration`

4. **CDDA Updates:** How to handle CDDA version updates?
   - **Recommendation:** Manual process - update submodule tag when intentionally upgrading CDDA

## Dev Agent Record

### Context Reference

- [Story Context 0.1](/Users/rek/MAIN/1. Projects/CDDAi/docs/story-context-0.0.1.xml)

### Agent Model Used

(To be filled during implementation)

### Debug Log References

(To be filled during implementation)

### Completion Notes List

(To be filled during implementation)

### File List

(To be filled during implementation)

### Change Log

- 2025-10-12: Story 0.1 created - CDDA Distribution Management foundational infrastructure
