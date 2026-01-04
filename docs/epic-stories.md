# CDDAi - Epic Breakdown

**Author:** Adrian
**Date:** 2025-10-12
**Project Level:** Level 2 (Small complete system)
**Target Scale:** 8-12 stories across 2 epics, 2-3 week MVP timeline

---

## Epic Overview

### Epic 1: Core Infrastructure - Perception and Execution Layer
**Goal:** Build reliable foundation for game state capture and control
**Priority:** P0 (Must have for MVP)
**Timeline:** Week 1 (Days 1-7)
**Story Count:** 6 stories

### Epic 2: Agent Intelligence - Knowledge and Decision-Making
**Goal:** Enable AI to understand CDDA mechanics and make intelligent survival decisions
**Priority:** P0 (Must have for MVP)
**Timeline:** Week 2-3 (Days 8-21)
**Story Count:** 6 stories

**Total Stories:** 12 stories
**Total Timeline:** 2-3 weeks

---

## Epic Details

## Epic 1: Core Infrastructure - Perception and Execution Layer

**Epic Goal:** Build reliable foundation for game state capture and control

**Epic Success Criteria:**
- System can launch CDDA and maintain stable terminal connection
- Captures all game state changes (ASCII visual + JSON structured data)
- Sends keypresses reliably with no missed inputs
- Runs for 30+ consecutive turns without crashes
- Handles CDDA crashes/restarts gracefully

---

### Story 0.1: Project Initialization and Environment Setup

**As a** system developer
**I want to** initialize project structure and development environment
**So that** I have a clean foundation for implementing all subsequent features

**Description:**
Create project repository structure, set up Python development environment, install base dependencies, and establish development workflows. This story establishes the foundation before any feature implementation begins.

**Acceptance Criteria:**
- [ ] Git repository initialized with .gitignore (Python, macOS, IDE files)
- [ ] Project directory structure created: `src/`, `tests/`, `data/`, `docs/`, `logs/`
- [ ] Python virtual environment created and activated
- [ ] Base dependencies installed: `pip install pexpect` (+ any development tools)
- [ ] README.md created with: project description, setup instructions, usage guide
- [ ] DEVELOPMENT.md created with: architecture overview, project structure explanation, coding conventions
- [ ] Verify CDDA installation and can launch manually in terminal
- [ ] Validate Claude Code CLI access (run simple test query)

**Technical Notes:**
- Use Python 3.8+ (ensure compatibility with pexpect and Claude Code)
- Virtual environment: `python3 -m venv venv` then `source venv/bin/activate`
- Document CDDA path (may need absolute path for pexpect.spawn())
- Create `requirements.txt` for dependency tracking
- Consider adding pre-commit hooks for code quality (optional for MVP)

**Project Structure:**
```
CDDAi/
├── src/
│   ├── __init__.py
│   ├── terminal_control.py    # Story 1.1
│   ├── ascii_parser.py         # Story 1.2
│   ├── json_reader.py          # Story 1.3
│   ├── state_manager.py        # Story 1.4
│   ├── knowledge_base/         # Story 2.1
│   ├── decision_loop.py        # Story 2.3
│   └── goal_manager.py         # Story 2.4
├── tests/                      # Unit tests
├── data/
│   └── knowledge/              # Knowledge base files
├── docs/                       # Planning documents
├── logs/                       # Session logs
├── requirements.txt
├── README.md
└── DEVELOPMENT.md
```

**Estimated Effort:** 0.5-1 day (Day 0 setup)
**Priority:** P0 (foundation for all other work)

---

### Story 1.1: Terminal Process Control with pexpect

**As a** system developer
**I want to** programmatically launch and control CDDA in a pseudo-terminal
**So that** the AI agent can interact with the game via automated keypresses

**Description:**
Implement basic terminal process control using pexpect library. Spawn CDDA in a PTY, verify terminal connection is stable, and demonstrate ability to send basic keypresses (movement commands).

**Acceptance Criteria:**
- [ ] pexpect successfully spawns CDDA process in pseudo-terminal
- [ ] System maintains stable terminal connection for 5+ minutes
- [ ] Can send single-character keypresses (test with directional movement: h/j/k/l)
- [ ] Can send multi-character commands (test with menu navigation: i for inventory)
- [ ] Terminal process cleanup works correctly on exit (no zombie processes)
- [ ] Basic logging implemented (log all sent keypresses with timestamps)

**Technical Notes:**
- Use `pexpect.spawn('cataclysm-tiles')` or path to CDDA binary
- Configure `.logfile` for debugging
- Set appropriate timeout values (turn-based = no hard latency requirements)
- Reference ADR-001 for pexpect best practices

**Estimated Effort:** 1-2 days
**Priority:** P0 (blocker for all other work)

---

### Story 1.2: ASCII Screen Capture and Parsing

**Status**: ✅ DONE (Infrastructure) - ⚠️ PARTIAL (ScreenParser implementation deferred to Story 2.6)

**Completion Notes**:
- Screen capture infrastructure complete and validated ✓
- ScreenParser class created with proper interface ✓
- ANSI parsing and field extraction incomplete - discovered during Story 2.6 validation
- Full implementation completed as Story 2.6 Task 1.5

**As a** system developer
**I want to** capture and parse ASCII terminal output from CDDA
**So that** the AI can see the visual game state (what the player sees)

**Description:**
Implement screen capture from pexpect terminal buffer. Parse ASCII output to extract structured information: player position, visible map, status bars (HP, hunger, thirst), menu states, message log.

**Acceptance Criteria:**
- [ ] Captures complete terminal buffer (80x24 minimum, larger if configured)
- [ ] Handles ANSI escape sequences correctly (color codes, cursor positioning)
- [ ] Extracts player status information: HP, hunger, thirst, position
- [ ] Extracts visible map area (tiles around player)
- [ ] Detects current UI context (main game vs inventory menu vs crafting menu)
- [ ] Parses message log (last 3-5 messages)
- [ ] Handles screen redraws and partial updates correctly
- [ ] Parser works reliably across 20+ consecutive turns

**Technical Notes:**
- Use `game.expect(pexpect.TIMEOUT, timeout=0.1)` to capture buffer
- May need ANSI parsing library or custom regex for color code stripping
- Create structured data format (dict/class) for parsed state
- Test with various game screens: main game, inventory, crafting, combat

**Estimated Effort:** 2-3 days
**Priority:** P0 (core perception layer)

---

### Story 1.3: JSON Game State Reader

**As a** system developer
**I want to** read and parse CDDA's JSON data files
**So that** the AI has access to complete structured game data (ground truth)

**Description:**
Implement JSON file reader for CDDA's save files and game data files. Extract structured information: complete inventory, character stats, world state, item definitions, recipe data.

**Acceptance Criteria:**
- [ ] Reads CDDA save file JSON successfully
- [ ] Parses player character data: stats, skills, traits, health status
- [ ] Parses complete inventory (not just visible items)
- [ ] Parses nearby terrain and objects
- [ ] Reads game data files: item definitions, recipe database
- [ ] Handles missing or malformed JSON gracefully (error logging, no crash)
- [ ] Creates structured data format compatible with ASCII parser output
- [ ] Performance: Parsing completes within 500ms

**Technical Notes:**
- Locate CDDA save files (typically ~/.cataclysm-dda/save/)
- Use Python `json` module for parsing
- May need to handle CDDA's specific JSON format quirks
- Consider caching static data (item definitions) vs dynamic data (save state)

**Estimated Effort:** 2 days
**Priority:** P0 (completes hybrid perception)

---

### Story 1.4: Hybrid State Representation

**As a** system developer
**I want to** combine ASCII and JSON data into unified game state
**So that** the AI has both visual context and complete structured data

**Description:**
Create hybrid state combiner that merges ASCII visual capture and JSON structured data into single unified representation. Provide validation (cross-check ASCII vs JSON), redundancy (use JSON when ASCII parsing fails), and rich context (visual + complete data).

**Acceptance Criteria:**
- [ ] Unified state object contains: visual map, player status, inventory, nearby objects, current UI context, message log, timestamp
- [ ] Validation: Cross-checks ASCII-parsed HP against JSON HP (log discrepancies)
- [ ] Fallback logic: Uses JSON data when ASCII parsing fails for specific fields
- [ ] State serialization: Can save state snapshot to file for debugging
- [ ] State comparison: Can diff two states to identify changes
- [ ] Performance: State creation <100ms per turn
- [ ] Documentation: Clear schema for state object structure

**Technical Notes:**
- Design state object as Python dataclass or dict with well-defined schema
- Prioritize JSON data when conflicts occur (ground truth)
- Include both "what changed" (delta) and "complete state" (snapshot)
- This becomes the input to AI decision-making

**Estimated Effort:** 1-2 days
**Priority:** P0 (bridges perception to intelligence)

---

### Story 1.5: Error Handling and Session Management

**As a** system developer
**I want to** handle common failure modes and manage session lifecycle
**So that** the system runs reliably for extended gameplay sessions

**Description:**
Implement robust error handling for: CDDA crashes, terminal hangs, invalid keypresses, unexpected game states. Add session management: graceful startup, stable operation, clean shutdown, basic logging.

**Acceptance Criteria:**
- [ ] Detects CDDA crash (process exit) and logs failure
- [ ] Detects terminal hang (no output for 10+ seconds) and logs timeout
- [ ] Handles invalid keypresses gracefully (logs error, continues)
- [ ] Saves decision logs to file on shutdown
- [ ] Cleanup: Closes terminal, saves logs, no zombie processes
- [ ] Runs for 60+ consecutive turns (approximately 1 hour real-time) without crashes
- [ ] Recovery: Can restart CDDA process after crash (manual trigger for MVP)
- [ ] Comprehensive logging: All I/O events, state captures, errors with timestamps

**Technical Notes:**
- Use try/except blocks around critical operations
- Implement watchdog timer for hang detection
- Log to structured format (JSON lines or similar for easy parsing)
- Consider basic checkpoint/resume (optional for MVP, may defer to V2)

**Estimated Effort:** 2 days
**Priority:** P1 (nice to have for demo, not blocking initial testing)

---

## Epic 2: Agent Intelligence - Knowledge and Decision-Making

**Epic Goal:** Enable AI to understand CDDA mechanics and make intelligent survival decisions

**Epic Success Criteria:**
- Knowledge base contains sufficient information for 3-day survival
- AI can query knowledge and retrieve relevant information based on game state
- AI makes contextually appropriate decisions (no random actions)
- AI survives 3 in-game days in 80%+ of attempts
- Decision logs show clear reasoning chain for each action

---

### Story 2.1: Knowledge Base Creation

**As a** system developer
**I want to** create file-based knowledge base with CDDA mechanics and strategies
**So that** the AI has information needed to make intelligent survival decisions

**Description:**
Curate and structure knowledge base containing: game mechanics (hunger, thirst, health, temperature, sleep, morale), keybinding mappings (414 commands → actions), item and recipe data (from CDDA JSON), 2-3 high-quality survival guides for early-game priorities.

**Acceptance Criteria:**
- [ ] Game mechanics documented: hunger/thirst/health/temperature/sleep/morale systems
- [ ] Complete keybinding mapping: 414 commands with action descriptions
- [ ] Item database: Essential early-game items with properties and uses
- [ ] Recipe database: Crafting recipes for basic survival tools (stone axe, wooden spear, makeshift crowbar, etc.)
- [ ] Survival guides: 2-3 curated guides covering early-game priorities (shelter, food, water, tools, safety)
- [ ] Organized structure: Clear folder/file organization for easy navigation
- [ ] Format: Markdown and/or JSON files (no database required for MVP)
- [ ] Validation test: Can answer "What do I need to craft a stone axe?" using knowledge base

**Technical Notes:**
- Extract item/recipe data from CDDA's game JSON files
- Source survival guides from: CDDA wiki, Reddit r/cataclysmdda, quality YouTube video transcripts
- Prioritize breadth over depth (cover all systems briefly vs exhaustive detail on one system)
- Simple file structure: mechanics/, keybindings/, items/, recipes/, guides/

**Validation Checkpoint (CRITICAL):**
Before proceeding to Story 2.2, validate knowledge base quality with 10 test questions:
1. "What do I need to craft a stone axe?" → Verify correct recipe
2. "What keypress opens the crafting menu?" → Verify keybinding accuracy
3. "How do I treat a bleeding wound?" → Verify medical knowledge
4. "What should I prioritize in first 24 hours?" → Verify strategy guidance
5. "What items provide clean water?" → Verify item knowledge
6. Plus 5 additional scenario-specific questions

**Validation Success Criteria:** 8/10 questions answered correctly with complete information. If <8/10, identify knowledge gaps and update base before proceeding.

**Estimated Effort:** 3-4 days (knowledge curation is time-intensive)
**Priority:** P0 (AI cannot function without knowledge)

---

### Story 2.2: Context-Aware Knowledge Retrieval

**As a** system developer
**I want to** load relevant knowledge subset based on current game situation
**So that** Claude's context window contains appropriate information for decision-making

**Description:**
Implement knowledge retrieval system that analyzes current game state and loads relevant knowledge into context. Use simple keyword/rule-based matching (defer vector DB to V2). Examples: Load crafting recipes when near crafting menu, load combat tactics when enemies nearby, load food/water info when hunger/thirst critical.

**Acceptance Criteria:**
- [ ] Analyzes game state to determine context (crafting, combat, exploration, resource management)
- [ ] Loads relevant knowledge files based on context
- [ ] Respects Claude's context window limit (~200K tokens)
- [ ] Prioritization: Load critical knowledge first (survival mechanics always included)
- [ ] Performance: Retrieval completes within 1 second
- [ ] Includes keybinding mappings for relevant actions (e.g., crafting keys when in crafting context)
- [ ] Test cases: 5+ scenarios with different contexts, verify correct knowledge loaded
- [ ] Fallback: If context unclear, load general early-game survival knowledge

**Technical Notes:**
- Simple rule-based system sufficient for MVP (e.g., "if hunger < 30% → load food knowledge")
- May use keyword matching on recent message log
- Consider knowledge priority tiers: critical (always load), contextual (load if relevant), reference (load on-demand)
- Vector database and semantic search deferred to V2

**Estimated Effort:** 2 days
**Priority:** P0 (connects knowledge to decisions)

---

### Story 2.3: Claude Decision Loop Integration

**As a** system developer
**I want to** integrate Claude API for AI decision-making
**So that** the agent can analyze game state and select appropriate actions

**Description:**
Implement AI decision loop: Capture game state → Format state + knowledge for Claude → Call Claude API → Parse action decision → Execute keypress → Log result. Handle Claude API errors, validate action outputs, ensure decisions are contextually appropriate.

**Acceptance Criteria:**
- [ ] Formats game state into clear natural language description for Claude
- [ ] Includes relevant knowledge in Claude prompt
- [ ] Calls Claude API successfully (via Claude Code CLI integration)
- [ ] Parses Claude response to extract: selected action (keypress), reasoning (why this action)
- [ ] Validates action: Is it a valid CDDA keybinding? Is it contextually appropriate?
- [ ] Executes action via pexpect keypress
- [ ] Decision latency: <5 seconds per turn (average)
- [ ] Error handling: Claude API failures, invalid action responses, timeout handling
- [ ] Logs: Complete decision log with state, reasoning, action, outcome

**Technical Notes:**
- Use Claude Code CLI for API access (already available in environment)
- Prompt engineering: Clear instructions, examples of good decisions, available actions
- Response format: Encourage structured output (JSON or clear delimiters for parsing)
- Consider single-shot decision (no multi-turn conversation) for simplicity

**Estimated Effort:** 2-3 days
**Priority:** P0 (core intelligence layer)

---

### Story 2.4: Goal Execution System

**As a** system user (Adrian, for MVP)
**I want to** specify high-level goals and have AI execute autonomously
**So that** I can run "survive 3 days" scenario without manual intervention

**Description:**
Implement goal management system that accepts high-level objectives ("survive 3 days from shelter start"), tracks goal progress, and determines when goal is achieved or failed. Provide AI with goal context in each decision loop.

**Acceptance Criteria:**
- [ ] Accepts goal specification: text description + success criteria (e.g., "survive 3 days" = character alive after 72 in-game hours)
- [ ] Tracks goal progress: Current in-game time, character status, completion percentage
- [ ] Includes goal in Claude prompt: "Your goal: survive 3 days. Current progress: Day 1, Hour 8"
- [ ] Detects goal completion: Character alive at day 3 (success)
- [ ] Detects goal failure: Character death (failure)
- [ ] Provides goal-relevant guidance to AI: "Prioritize food/water/shelter for 3-day survival"
- [ ] Logs goal achievement or failure with final state
- [ ] Supports manual termination (user can stop run early)

**Technical Notes:**
- MVP supports single goal type: "survive N days from shelter start"
- Goal context added to every Claude prompt for consistent decision-making
- Track in-game time from JSON state
- V2 can expand to more complex goals ("find vehicle", "raid hospital")

**Estimated Effort:** 1-2 days
**Priority:** P0 (defines MVP success)

---

### Story 2.5: Decision Logging and Observability

**As a** system developer
**I want to** comprehensive logs of all AI decisions with reasoning
**So that** I can debug issues, analyze strategy, and create demo narration

**Description:**
Implement detailed decision logging system capturing: game state at decision time, Claude's reasoning, action executed, outcome observed, timestamp and turn number. Create log analysis tools for reviewing gameplay sessions.

**Acceptance Criteria:**
- [ ] Logs every decision with: timestamp, turn number, game state snapshot, Claude reasoning, action selected, outcome
- [ ] Log format: Structured (JSON lines) for easy parsing and analysis
- [ ] Separate log files per session (timestamp-based naming)
- [ ] Log analysis script: Reads log file, generates summary statistics (decisions per minute, survival time, common actions)
- [ ] Log viewer: Simple script to display decision sequence in human-readable format
- [ ] Performance: Logging does not slow down decision loop (<100ms overhead)
- [ ] Storage: Logs compressed or pruned after session (balance detail vs disk space)

**Technical Notes:**
- Use Python logging module or custom JSON line writer
- Consider log levels: DEBUG (full state), INFO (decision + reasoning), ERROR (failures)
- Logs will feed into demo video narration
- May want simple web viewer (optional, defer to V2)

**Estimated Effort:** 1-2 days
**Priority:** P1 (important for debugging and demo, not blocking initial testing)

---

### Story 2.6: 3-Day Survival Scenario Testing and Refinement

**As a** system developer
**I want to** test and refine AI decision-making for 3-day survival
**So that** the MVP meets 80%+ success rate target

**Description:**
Run multiple 3-day survival attempts, analyze failures, refine knowledge base and prompt engineering, iterate until success rate reaches 80%+. Create demo recording of successful run.

**Acceptance Criteria:**
- [ ] Runs 10+ test attempts of 3-day survival from shelter start
- [ ] Success rate: ≥80% (8+ successful runs out of 10)
- [ ] Failure analysis: Document failure modes (starvation? zombie attack? crafting errors?)
- [ ] Knowledge refinement: Update knowledge base based on failure patterns
- [ ] Prompt refinement: Adjust Claude prompt based on decision quality issues
- [ ] Performance validation: Average decision latency <5 seconds, system stability (no crashes)
- [ ] Demo recording: Record 1 complete successful 3-day run with decision logs
- [ ] Documentation: Write analysis of AI strategy and decision patterns

**Technical Notes:**
- This is iterative testing and refinement story (may take 3-5 days)
- Expect multiple knowledge base updates as failure modes are discovered
- May need to adjust goal priorities in prompts (e.g., "water is more critical than food in first 24 hours")
- Demo recording will be input to final video creation (post-MVP)

**Estimated Effort:** 3-5 days
**Priority:** P0 (defines MVP success)

---

## Implementation Sequence

### Day 0: Project Foundation
- **Story 0.1:** Project Initialization and Environment Setup (0.5-1 day)
  - Repository structure, Python environment, base dependencies
  - Validate CDDA installation and Claude Code access

### Week 1: Core Infrastructure
- Days 1-2: Story 1.1 (Terminal control) + Story 1.2 start (ASCII capture)
- Days 3-4: Story 1.2 finish (ASCII parsing) + Story 1.3 (JSON reader)
- Days 5-6: Story 1.4 (Hybrid state) + Story 1.5 start (Error handling)
- Day 7: Story 1.5 finish + Epic 1 integration testing

### Week 2: Agent Intelligence Foundation
- Days 8-11: Story 2.1 (Knowledge base creation - longest task)
  - **Checkpoint:** Knowledge base validation (10 test questions, 8/10 pass rate)
- Days 12-13: Story 2.2 (Knowledge retrieval) + Story 2.3 start (Claude integration)
- Day 14: Story 2.3 finish (Decision loop working)

### Week 3: Goal Execution and Refinement
- Days 15-16: Story 2.4 (Goal system) + Story 2.5 (Logging)
- Days 17-21: Story 2.6 (Testing and refinement - iterative)

**Total Timeline:** 21-22 days (3 weeks including Day 0 setup)

**Critical Path:** Story 0.1 → 1.1 → 1.2 → 1.4 → 2.1 (+ validation) → 2.2 → 2.3 → 2.4 → 2.6

**Parallel Opportunities:**
- Story 1.3 (JSON reader) can partially parallel Story 1.2 (ASCII parser)
- Story 2.5 (Logging) can parallel Story 2.4 (Goal system)
- Story 1.5 (Error handling) can be incrementally added throughout

**Quality Gates:**
- **After Story 0.1:** Environment validated, CDDA launches, Claude Code accessible
- **After Epic 1:** Can capture game state and send keypresses reliably
- **After Story 2.1:** Knowledge base validated with 8/10 test questions passing
- **After Story 2.3:** Decision loop makes contextually appropriate choices
- **After Story 2.6:** 80%+ survival rate achieved on 3-day runs

---

_This epic breakdown provides detailed story-level requirements for Level 2 MVP implementation._
