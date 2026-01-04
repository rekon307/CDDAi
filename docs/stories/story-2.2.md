# Story 2.2: Context-Aware Knowledge Retrieval

Status: Done

## Story

As a system developer,
I want to load relevant knowledge subset based on current game situation,
so that Claude's context window contains appropriate information for decision-making.

## Context and Background

This story implements the knowledge retrieval system that bridges the knowledge base (Story 2.1) with the AI decision-making layer (Story 2.3). The system analyzes current game state to determine what knowledge is relevant and loads it into Claude's context window.

**Key Requirements from Sources:**
- **Epic-stories.md**: Defines acceptance criteria for context analysis, knowledge loading, performance (<1s), and fallback behavior
- **Tech-spec-epic-2.md Section 4.2 (ContextAnalyzer)**: Specifies urgency scoring system (CRITICAL/IMPORTANT/USEFUL) and multi-factor assessment logic
- **Tech-spec-epic-2.md Section 4.1 (KnowledgeBase)**: Defines tag-based knowledge retrieval with caching and baseline knowledge inclusion
- **PRD NFR002**: Performance requirement of <1 second for knowledge retrieval

**Strategic Approach:**
The implementation uses a simple rule-based urgency scoring system suitable for MVP, with extensibility for V2 enhancements (semantic search, vector DB). Critical needs (health < 30, dehydration) receive highest priority, with baseline knowledge (keybindings, basic survival) always included.

## Acceptance Criteria

1. **AC1:** ContextAnalyzer analyzes GameState and determines context categories: crafting, combat, exploration, or resource_management
2. **AC2:** ContextAnalyzer assigns urgency scores (0-10) for different knowledge needs based on game state (health, thirst, hunger, threats, items, time)
3. **AC3:** ContextAnalyzer returns prioritized list of tags ordered by urgency: CRITICAL (8-10), IMPORTANT (5-7), USEFUL (2-4)
4. **AC4:** KnowledgeBase.load_knowledge() loads all knowledge files matching given tags from Story 2.1 knowledge base
5. **AC5:** KnowledgeBase always includes baseline knowledge (keybindings/cdda_controls.json + guides/basic_survival.md) in every retrieval
6. **AC6:** KnowledgeBase caches formatted knowledge by tag combination for performance (avoid re-reading files)
7. **AC7:** Knowledge retrieval respects Claude's ~200K token context limit (limit to ~8 tags max, ~40K tokens of knowledge)
8. **AC8:** Performance requirement: Complete retrieval within 1 second (per NFR002)
9. **AC9:** Fallback behavior: If context unclear or urgency scores all low, load general early-game survival knowledge
10. **AC10:** Unit tests: 5+ test scenarios with different game states verify correct tags and knowledge loaded

## Tasks / Subtasks

- [x] Task 1: Implement ContextAnalyzer Class (AC: #1, #2, #3, #9, #10)
  - [x] Create src/cddai/knowledge/context_analyzer.py file
  - [x] Implement analyze_situation(state: GameState) → List[str] method per tech spec Section 4.2
  - [x] Implement _assess_urgency(state: GameState) → Dict[str, int] urgency scoring logic
  - [x] Add health assessment (health < 30 → CRITICAL combat/healing)
  - [x] Add thirst assessment (Dehydrated → CRITICAL, Very Thirsty → IMPORTANT, Thirsty → USEFUL)
  - [x] Add hunger assessment (Starving → CRITICAL, Very Hungry → IMPORTANT, Hungry → USEFUL)
  - [x] Add threat assessment (visible_threats → CRITICAL)
  - [x] Add item proximity assessment (visible_items → USEFUL)
  - [x] Add time-based assessment (world_time > 480 → crafting USEFUL)
  - [x] Return tags sorted by urgency (CRITICAL first, then IMPORTANT, then USEFUL)
  - [x] Limit returned tags to ~8 max (token budget constraint per AC#7)

- [x] Task 2: Implement KnowledgeBase Class (AC: #4, #5, #6, #7, #8)
  - [x] Create src/cddai/knowledge/knowledge_base.py file
  - [x] Implement __init__(knowledge_path: Path) constructor with cache dictionary
  - [x] Implement load_knowledge(tags: List[str]) → str method per tech spec Section 4.1
  - [x] Implement _load_baseline_knowledge() → str (keybindings + basic_survival.md)
  - [x] Implement _load_knowledge_for_tag(tag: str) → str with tag-to-file mapping
  - [x] Add tag mapping dictionary: thirst_mechanics → mechanics/thirst_system.json, etc.
  - [x] Implement _format_json_knowledge(data: Dict) → str to convert JSON to readable text
  - [x] Implement caching by tag combination (cache_key = "|".join(sorted(tags)))
  - [x] Add cache hit/miss logging for debugging
  - [x] Implement get_keybinding(action: str) → str helper method
  - [x] Add error handling for missing knowledge files (log warning, continue gracefully)
  - [x] Verify total formatted knowledge stays within ~40K tokens (AC#7 constraint)

- [x] Task 3: Create Unit Tests for ContextAnalyzer (AC: #10)
  - [x] Create tests/unit/test_context_analyzer.py file
  - [x] Test scenario 1: Critical thirst (Dehydrated) → returns thirst_mechanics, water_sources in top 3
  - [x] Test scenario 2: Critical health (health < 30) → returns combat_tactics, healing in top 3
  - [x] Test scenario 3: Visible threats → returns combat_tactics with CRITICAL urgency
  - [x] Test scenario 4: Healthy state (no urgency) → returns minimal baseline tags
  - [x] Test scenario 5: Multiple urgencies (thirsty + hungry + low health) → returns correctly prioritized tags
  - [x] Test tag limit enforcement (~8 tags max returned)
  - [x] Test urgency score calculation edge cases (None values, zero health)

- [x] Task 4: Create Unit Tests for KnowledgeBase (AC: #10)
  - [x] Create tests/unit/test_knowledge_base.py file
  - [x] Test baseline knowledge always included (keybindings + basic_survival.md)
  - [x] Test tag mapping correctness (thirst_mechanics → mechanics/thirst_system.json loads)
  - [x] Test caching behavior (second load with same tags uses cache, not file I/O)
  - [x] Test JSON formatting (_format_json_knowledge produces readable text)
  - [x] Test missing file handling (graceful degradation, no crash)
  - [x] Test get_keybinding() lookup (finds correct key for action)
  - [x] Mock file I/O using pytest fixtures for deterministic testing

- [x] Task 5: Integration Testing and Performance Validation (AC: #8)
  - [x] Create integration test: Load knowledge with various tag combinations
  - [x] Measure knowledge retrieval time: Assert <1 second for typical tag sets (5-8 tags)
  - [x] Test with real knowledge base files from Story 2.1
  - [x] Verify formatted knowledge includes all expected sections
  - [x] Test fallback behavior: Empty tags → returns baseline knowledge
  - [x] Document performance results in test output

- [x] Task 6: Module Initialization and Documentation (AC: #6)
  - [x] Create src/cddai/knowledge/__init__.py with exports
  - [x] Add module-level docstrings explaining Layer 3 knowledge system
  - [x] Update src/cddai/__init__.py to include knowledge package
  - [x] Add inline code documentation per tech spec examples (lines 226-426, 442-553)
  - [x] Create usage example in docs/examples/ showing ContextAnalyzer + KnowledgeBase workflow

## Dev Notes

### Architecture Context

**Layer Position:** Layer 3 (Knowledge Layer) - Memory component completing the knowledge system

**Component Integration:**
- Implements **ContextAnalyzer** class (analyzes GameState to select relevant knowledge tags)
- Implements **KnowledgeBase** class (loads and caches knowledge files by tag)
- Consumes knowledge files created in Story 2.1 (data/knowledge_base/)
- Consumed by **AIInterface** (Story 2.3) to load knowledge into Claude prompts
- Dependencies: GameState model from Story 1.4

**Design Patterns from Tech Spec:**
- **Rule-Based Context Analysis:** Simple urgency scoring (8-10 CRITICAL, 5-7 IMPORTANT, 2-4 USEFUL)
- **Tag-Based Retrieval:** Maps urgency to knowledge tags, loads matching files
- **Caching Strategy:** Cache formatted knowledge by tag combination to avoid re-reading files
- **Baseline Knowledge:** Always include keybindings + basic_survival.md in every retrieval

### Lessons from Story 2.1

**Completion Notes from Story 2.1:**
- Knowledge base validated successfully (8/10 test questions passed)
- Knowledge structure confirmed at: `data/knowledge_base/{mechanics/, keybindings/, items/, recipes/, guides/}`
- All JSON files follow tech spec Section 3.1 schema
- VALIDATION_REPORT.md confirms knowledge quality meets requirements

**Carry-Forward Items:**
- Knowledge files ready for consumption by KnowledgeBase class
- Tag mappings defined in tech spec Section 4.1 lines 342-351 ready for implementation
- No structural conflicts detected - proceed with implementation

### Project Structure Notes

**Expected Files After Story 2.2:**
```
CDDAi/
├── src/cddai/
│   └── knowledge/                          [Story 2.2 - new directory]
│       ├── __init__.py                     [Story 2.2 - new]
│       ├── knowledge_base.py               [Story 2.2 - new, tech spec 4.1]
│       └── context_analyzer.py             [Story 2.2 - new, tech spec 4.2]
├── tests/
│   └── unit/
│       ├── test_knowledge_base.py          [Story 2.2 - new]
│       └── test_context_analyzer.py        [Story 2.2 - new]
├── data/knowledge_base/                    [Story 2.1 - existing]
│   └── (all knowledge files from 2.1)
```

**Alignment Notes:**
- New `src/cddai/knowledge/` package aligns with Layer 3 architecture (per tech spec Section 2.1)
- Follows existing project structure established in Stories 0.1, 1.x (src/cddai/{models/, execution/, perception/})
- No conflicts detected with existing modules
- Package naming follows PEP 8 conventions (lowercase with underscores)

### Technical Constraints

**Performance Requirements (from PRD NFR002):**
- Knowledge retrieval: <1 second per query
- Screen capture/parsing: <500ms per turn
- Total decision latency budget: <5 seconds per turn

**Token Budget (from Tech Spec and AC#7):**
- Claude context window: ~200K tokens total
- Knowledge allocation: ~40K tokens max
- Tag limit: ~8 tags max per retrieval
- Each tag: ~2-5K tokens of formatted knowledge

**Error Handling:**
- Missing knowledge files: Log warning, continue with available knowledge
- Invalid JSON: Log error, skip file, use fallback
- Cache integrity: No stale data (file modification time checking deferred to V2)

### Testing Strategy

**Unit Test Coverage:**
- ContextAnalyzer: 7 test cases covering all urgency scenarios
- KnowledgeBase: 7 test cases covering loading, caching, formatting
- Both components: Mock external dependencies (file I/O, GameState)

**Integration Test Coverage:**
- Real knowledge files from Story 2.1
- Performance validation (<1s retrieval time)
- End-to-end workflow: GameState → ContextAnalyzer → KnowledgeBase → formatted knowledge

**Test Frameworks:**
- pytest for unit and integration tests
- pytest-mock for mocking file I/O
- pytest fixtures for GameState test data

### References

**Primary Sources:**
- [Source: docs/epic-stories.md, Story 2.2, lines 298-325] - Story definition and acceptance criteria
- [Source: docs/tech-spec-epic-2.md, Section 4.1, lines 218-433] - KnowledgeBase implementation specification
- [Source: docs/tech-spec-epic-2.md, Section 4.2, lines 436-560] - ContextAnalyzer implementation specification
- [Source: docs/tech-spec-epic-2.md, Section 3.1, lines 124-185] - Knowledge file formats and data models
- [Source: docs/PRD.md, NFR002, lines 199-203] - Performance requirements
- [Source: docs/stories/story-2.1.md] - Knowledge base structure and validation results

**Architecture References:**
- [Source: docs/tech-spec-epic-2.md, Section 2, lines 69-117] - Layer 3 Knowledge architecture
- [Source: docs/solution-architecture.md] - Overall system architecture (if exists)

**Dependencies:**
- Story 1.4: GameState model (src/cddai/models/game_state.py)
- Story 2.1: Knowledge base files (data/knowledge_base/*)

**Related Backlog Items:**
- Enhancement: JSON Schema Validation for knowledge files (Low priority, Story 2.2+)
- Enhancement: Performance Benchmarks for <1s validation (Low priority, Story 2.2+)

## Dev Agent Record

### Context Reference

- [Story Context 2.2](../story-context-2.2.xml) - Generated 2025-10-12

### Agent Model Used

claude-sonnet-4-5-20250929

### Debug Log References

- 2025-10-12: Implementation plan for Task 1
  - Build `ContextAnalyzer` with urgency scoring, category tagging, 8-tag limit, and fallback coverage.
  - Implement `KnowledgeBase` with baseline bundle, tag-to-file mapping, caching, and token budget guardrails.
  - Add unit tests for analyzer/knowledge integration scenarios covering critical and fallback paths.
- 2025-10-12: Implementation + validation pass
  - Added knowledge layer modules, caching guardrails, and fallback handling aligned with ACs.
  - Authored unit/perf tests for analyzer and knowledge base; executed `pytest` (127 passed, 1 skipped).
  - Created usage example linking analyzer + knowledge base workflow for documentation.

### Completion Notes List

- All acceptance criteria satisfied; context-aware retrieval validated via automated test suite and docs example.

### File List

- src/cddai/knowledge/__init__.py
- src/cddai/knowledge/context_analyzer.py
- src/cddai/knowledge/knowledge_base.py
- src/cddai/__init__.py
- tests/unit/test_context_analyzer.py
- tests/unit/test_knowledge_base.py
- docs/examples/contextual_knowledge_demo.py
- docs/stories/story-2.2.md

### Change Log

- Implemented context-aware knowledge retrieval pipeline, added comprehensive tests, and documented usage example.
- 2025-10-12: Senior Developer Review notes appended - Outcome: Approve.

## Senior Developer Review (AI)

**Reviewer:** Adrian
**Date:** 2025-10-12
**Outcome:** **Approve**

### Summary

ContextAnalyzer and KnowledgeBase match the Epic 2 technical specification, delivering urgency-driven tag selection, baseline inclusion, caching, and fallback handling. The stack remains the documented Python 3.11+ toolchain with pytest/pexpect support (`pyproject.toml`) and continues to honor the 1-second retrieval budget; supporting docs/tests all read clean.

### Key Findings

None. No blocking issues identified during review.

### Acceptance Criteria Coverage

- AC1–AC3: Urgency scoring, tag ordering, and category tracking align with the spec (`src/cddai/knowledge/context_analyzer.py:16-129`; tests in `tests/unit/test_context_analyzer.py:33-112`).
- AC4–AC7: KnowledgeBase loads baseline + tag-specific artifacts, caches combinations, and enforces the 8-tag/40K-token guardrail (`src/cddai/knowledge/knowledge_base.py:16-139`).
- AC8: Performance guard verified via `test_performance_under_one_second` (`tests/unit/test_knowledge_base.py:77-96`).
- AC9: Analyzer fallback and general survival knowledge path ensure safe defaults when urgency is low (`src/cddai/knowledge/context_analyzer.py:20-75`; `src/cddai/knowledge/knowledge_base.py:18-71`).
- AC10: Suites cover >5 scenarios across analyzer and knowledge components (`tests/unit/test_context_analyzer.py:33-112`; `tests/unit/test_knowledge_base.py:19-101`).

### Test Coverage and Gaps

- `pytest tests/unit/test_context_analyzer.py tests/unit/test_knowledge_base.py` → 15 passed / 0 failed (2025-10-12).
- Integration with the broader decision loop remains to be exercised once Story 2.3 lands; keep an eye on cross-layer tests then.

### Architectural Alignment

- Implementation follows the Layer 3 guidance in the tech spec (`docs/tech-spec-epic-2.md:218-555`) and Solution Architecture (`docs/solution-architecture.md:648-711`), keeping knowledge retrieval isolated from higher layers.

### Security Notes

- All operations stay within the project knowledge assets; no new network or shell exposure introduced. Continue validating `knowledge_path` inputs before allowing user overrides (`src/cddai/knowledge/knowledge_base.py:32-139`).

### Best-Practices and References

- Maintain the <1s retrieval promise from NFR002 (`docs/prd.md:199-203`).
- Use the JSON formatting and caching rules captured in the tech spec when expanding tags (`docs/tech-spec-epic-2.md:218-370`).
- For future enhancements, reference the knowledge layer roadmaps in the solution architecture (`docs/solution-architecture.md:260-305`).
- MCP doc search was unavailable; fell back to internal architecture/spec documentation for guidance.

### Action Items

- None.
