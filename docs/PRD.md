# CDDAi Product Requirements Document (PRD)

**Author:** Adrian
**Date:** 2025-10-12
**Project Level:** Level 2 (Small complete system)
**Project Type:** Desktop application (Python terminal automation)
**Target Scale:** 12 stories across 2 epics, 2-3 week MVP timeline

---

## Description, Context and Goals

### Description

**CDDAi** is an AI-powered assistant system that makes Cataclysm: Dark Days Ahead (CDDA) - a notoriously complex hardcore roguelike - accessible through intelligent AI guidance.

**The Problem:** CDDA is an incredibly deep survival roguelike with 414+ keybindings and complex interlocking systems. New players face overwhelming cognitive load and typically abandon the game before experiencing its depth. The hardcore roguelike genre remains inaccessible to casual players who might enjoy it with proper guidance.

**The Solution:** CDDAi bridges the accessibility gap by providing an AI companion that understands CDDA's mechanics, controls, and strategies. The MVP focuses on **Agent Mode** - where the AI plays autonomously with high-level direction from the user, demonstrating optimal survival strategies.

**System Operation:**
- **Hybrid Data Capture:** Combines ASCII terminal screen capture and JSON game state parsing - the AI sees what you see plus structured game data
- **Knowledge System:** AI equipped with comprehensive CDDA knowledge base including mechanics, items, recipes, crafting trees, survival strategies, and the 414 keybindings mapped to actions
- **Intelligent Decision-Making:** AI uses Claude's reasoning capabilities to analyze current situation, identify priorities, and execute optimal actions
- **Agent Mode (MVP):** AI plays autonomously with high-level direction ("survive 3 days", "find a vehicle", "raid the hospital")

**Key Technology Decisions:**
- **Terminal I/O:** pexpect (Python automation library) - selected via ADR-001 for excellent documentation, proven reliability (21M weekly downloads), and simple API
- **AI/LLM:** Claude via Claude Code CLI (~200K context window)
- **Knowledge Storage:** File-based for MVP (JSON + markdown guides), with vector database planned for V2
- **Architecture Pattern:** Hybrid approach at every layer (ASCII+JSON capture, static+adaptive knowledge, context+external storage)

### Deployment Intent

**MVP for Portfolio Showcase**

This is a **demonstration/POC deployment** with dual strategic objectives:

1. **Primary Goal:** Create compelling portfolio showcase for AI dev agency
   - Target audience: Potential clients evaluating AI integration capabilities
   - Deliverable: 5-10 minute demo video showing autonomous 3-day survival
   - Timeline: 2-3 weeks to working demo

2. **Technical Validation Goal:** Prove core architectural concepts
   - Validate that Claude can learn CDDA mechanics via knowledge base
   - Prove hybrid architecture (ASCII+JSON, pexpect control) works reliably
   - Test AI decision-making quality in complex turn-based environment

**Not in Scope for MVP:**
- Production deployment to end users
- Distribution/packaging for casual players
- Commercial product launch
- Community beta testing

**Post-MVP Path (if validated):**
- V2: Add Copilot Mode for interactive assistance (3-6 months)
- V3: "Cursor meets CDDA" web interface with conversational gameplay (6-12 months)
- Platform play: Adapt framework to other roguelikes (NetHack, Dwarf Fortress)

### Context

**Why This Matters Now:**

Recent advances in AI (Claude, GPT-4) enable contextual, real-time assistance that can bridge CDDA's massive knowledge gap. For the first time, AI can understand complex game states and provide intelligent guidance - something impossible with traditional approaches (wikis, videos, Discord help).

**Strategic Value Beyond the Demo:**

While the immediate goal is a portfolio showcase, CDDAi demonstrates novel AI capabilities that translate to client value:
- Complex state parsing and real-time decision-making
- Hybrid architecture patterns for structured-yet-complex domains
- Knowledge system design for deep, evolving domains
- Non-trivial integration challenges solved (terminal automation, game state interpretation)

**Technical Advantages:**

CDDA's characteristics make it ideal for AI demonstration:
- **Turn-based nature:** AI has infinite decision time (no reaction speed required)
- **Structured data:** Game's JSON architecture provides ground truth for reliable state understanding
- **Proven AI fit:** Claude excels at complex reasoning, strategy, and contextual decision-making
- **Progressive enhancement:** Start with basic agent functionality, evolve toward sophisticated features

**Competitive Context:**

Most AI portfolios show trivial demos (chatbots, RAG apps). CDDAi demonstrates serious technical depth: managing 414+ keybindings, parsing ASCII+JSON hybrid data, making life-or-death strategic decisions in a permadeath environment, and operating autonomously for extended sessions.

### Goals

**MVP Goals (2-3 weeks):**

1. **Technical Proof of Concept** ✅
   - Demonstrate AI can autonomously play CDDA and survive 3 in-game days from shelter start
   - Success Metric: 80%+ survival rate across multiple runs
   - Validation: AI makes contextually appropriate decisions (no random keypresses, logical action sequences)

2. **Portfolio Showcase Creation** ✅
   - Create compelling 5-10 minute demo video showing successful 3-day survival with narration
   - Success Metric: Demo generates technical questions and interest in 100% of agency pitch presentations
   - Deliverable: Production-quality video suitable for client presentations

3. **Architecture Validation** ✅
   - Prove hybrid architecture (ASCII+JSON capture, pexpect control, file-based knowledge) works reliably
   - Success Metric: System runs for 3+ in-game days without crashes (<5 crashes per 100 turns)
   - Technical stability: Decision latency <5 seconds per turn (acceptable for turn-based game)

**Success Criteria Summary:**

| Metric | Target |
|--------|--------|
| Survival Rate | 80%+ (3-day runs) |
| Decision Quality | Contextually appropriate actions, explainable reasoning |
| System Stability | <5 crashes per 100 turns |
| Decision Latency | <5 seconds per turn |
| Demo Completeness | 5-10 min video with narration |
| Portfolio Impact | Generates interest in 100% of showings |

**Out of Scope for MVP (Deferred to V2+):**

- Copilot Mode (interactive assistance while player controls)
- Extended scenarios beyond 3-day survival
- Vector database for semantic knowledge retrieval
- Adaptive learning from gameplay patterns
- Web interface ("Cursor meets CDDA" vision)
- Support for multiple CDDA versions
- Distribution to end users

## Requirements

### Functional Requirements

**FR001: Terminal Game Control**
System SHALL programmatically launch CDDA in a terminal, send keypresses to control the game, and maintain reliable I/O synchronization for the duration of gameplay sessions.

**FR002: ASCII Screen Capture**
System SHALL capture real-time ASCII terminal output from CDDA (80x24+ terminal buffer), parse game state from visual display, and handle ANSI escape sequences, color codes, and special characters correctly.

**FR003: JSON Game State Parsing**
System SHALL read and parse CDDA's JSON data files (save files, item definitions, recipe data, monster data) to extract structured game state information that complements ASCII visual capture.

**FR004: Hybrid State Representation**
System SHALL combine ASCII visual context and JSON structured data into unified game state representation that provides both "what player sees" and complete ground truth for AI decision-making.

**FR005: Knowledge Base Access**
System SHALL maintain file-based knowledge base containing:
- Game mechanics database (hunger, thirst, health, temperature, sleep, morale systems)
- Complete keybinding mappings (414 commands → actions)
- Item and recipe data (extracted from game JSON)
- 2-3 curated survival strategy guides for early-game priorities

**FR006: AI Decision Loop**
System SHALL implement Agent Mode decision loop:
1. Capture current game state (ASCII + JSON)
2. Query Claude with game state + relevant knowledge subset
3. Receive action decision from Claude with reasoning
4. Execute action via keypress
5. Log decision and outcome
6. Repeat until goal achieved or failure

**FR007: Context-Aware Knowledge Retrieval**
System SHALL load relevant knowledge subset into Claude's context window based on current game situation (e.g., crafting-related knowledge when near crafting menu, combat knowledge when enemies nearby).

**FR008: Autonomous Goal Execution**
System SHALL accept high-level goals from user ("survive 3 days from shelter start") and autonomously execute actions to achieve goal without further human intervention until completion or failure.

**FR009: Decision Logging and Observability**
System SHALL log all decisions with:
- Game state snapshot at decision time
- Claude's reasoning for selected action
- Action executed (keypress sent)
- Outcome observation (state changes)
- Timestamp and turn number

**FR010: Error Handling and Recovery**
System SHALL handle common failure modes:
- CDDA crashes or hangs (detect and restart)
- Invalid keypresses (detect and retry with corrected action)
- Unexpected game states (log and request human intervention)
- Terminal rendering issues (fallback to JSON-only decisions if ASCII parse fails)

**FR011: Session Management**
System SHALL support:
- Long-running sessions (hours of gameplay) with stable terminal connection
- Graceful shutdown and cleanup (close CDDA, save logs)
- Basic checkpoint/resume for cost management (optional for MVP)

**FR012: Demo Recording Preparation**
System SHALL generate decision logs in format suitable for:
- Post-gameplay analysis and debugging
- Demo video narration creation
- Explanation of AI strategy and decision-making process

### Non-Functional Requirements

**NFR001: Reliability - System Stability**
- System MUST run for 3+ in-game days (approximately 2-4 hours real-time) without crashes
- Target: <5 crashes per 100 game turns
- Terminal I/O MUST remain synchronized (no missed keypresses or state updates)
- Recovery: Automatic retry on transient errors, graceful degradation on persistent issues

**NFR002: Performance - Decision Latency**
- AI decision latency MUST be <5 seconds per turn (acceptable for turn-based gameplay)
- Knowledge retrieval MUST not exceed 1 second per query
- Screen capture and parsing MUST complete within 500ms per turn
- Rationale: Turn-based nature eliminates real-time pressure; user experience not impacted by multi-second think time

**NFR003: Maintainability - Code Quality**
- Clear separation between components: screen capture, parser, knowledge retrieval, decision loop, execution
- Well-documented code with inline comments explaining non-obvious logic
- Comprehensive decision logs enable debugging of AI behavior
- Simple architecture (file-based knowledge, per-action decisions) prioritized over premature optimization

**NFR004: Platform Compatibility**
- MUST work on macOS (Darwin 25.0.0) - primary development and demo environment
- Target CDDA version: Latest stable release only (version lock for MVP)
- Terminal compatibility: Standard macOS Terminal or iTerm2
- Cross-platform support (Linux, Windows) explicitly OUT OF SCOPE for MVP

**NFR005: Development Velocity**
- System MUST be implementable by solo developer within 2-3 weeks
- Technology choices prioritize fast implementation: pexpect (simple API), file-based knowledge (no DB setup), per-action decisions (simpler than chunked planning)
- External dependencies minimized: single pip install (pexpect), existing Claude Code access
- "Perfect is the enemy of done" - optimize for working demo, not production robustness

## User Journeys

### Primary User Journey: Agency Stakeholder Watching Demo

**Persona:** Technical decision-maker evaluating AI development agencies

**Context:** Reviewing portfolio demos to assess technical capabilities for potential AI integration project

**Journey:**

1. **Discovery**
   - Stakeholder visits agency website or receives portfolio link
   - Sees "CDDAi: AI Agent for Complex Game Mastery" in portfolio
   - Intrigued by novel application (not another chatbot demo)

2. **Engagement**
   - Clicks demo video (5-10 minutes)
   - Watches AI autonomously navigate CDDA's first 3 days
   - Narration explains: game complexity (414 keybindings), AI decision-making process, hybrid architecture, survival strategies

3. **Technical Evaluation**
   - Observes AI handling complex scenarios: resource prioritization, threat avoidance, crafting decisions
   - Sees decision logs showing Claude's reasoning ("Need water urgently - health at 50%, thirst critical")
   - Understands technical challenges: state parsing, knowledge systems, real-time decision-making

4. **Value Recognition**
   - Realizes: "If they can make AI play one of the hardest games autonomously, they can handle our complex domain"
   - Thinks: "This demonstrates non-trivial AI integration, not just API calls"
   - Mental model shifts: Agency moves from "competent" to "innovative" category

5. **Action**
   - Bookmarks agency for serious consideration
   - Prepares technical questions for initial call
   - References CDDAi demo in internal discussions: "Remember that CDDA AI demo? We need that level of sophistication for our workflow automation"

**Success Indicators:**
- Stakeholder watches entire demo (not just first 30 seconds)
- Asks follow-up technical questions about architecture
- Explicitly mentions CDDAi when explaining why they chose agency

**Pain Points Addressed:**
- "How do I know this agency can handle complex AI integration?" → Demo proves it
- "Most AI portfolios show trivial examples" → CDDAi is non-trivial and novel
- "Can they solve real integration challenges?" → Terminal automation, state parsing, decision quality all demonstrated

## UX Design Principles

*(UX principles deferred - MVP is autonomous agent without user interface beyond terminal output and logs)*

**For Future Copilot Mode (V2):**
- Natural language interaction (conversational Q&A)
- Context-aware suggestions (based on current game state)
- Explainable AI (show reasoning for recommendations)
- Progressive disclosure (simple answers with drill-down option)

**For Web Interface Vision (V3):**
- "Cursor meets CDDA" conversational gameplay
- Seamless mode switching (player ↔ agent control)
- Visual tileset rendering (not ASCII-only)
- Chat-first interaction paradigm

## Epics

### Epic 1: Core Infrastructure - Perception and Execution Layer

**Goal:** Build reliable foundation for game state capture and control

**Scope:**
- Terminal I/O using pexpect (spawn CDDA, send keypresses)
- ASCII screen capture and parsing (extract game state from visual display)
- JSON game state reader (parse save files and data files)
- Hybrid state combiner (merge ASCII + JSON into unified representation)
- Error handling and session management

**Success Criteria:**
- System can launch CDDA, play for 30+ turns, capture all state changes
- No missed keypresses or I/O synchronization issues
- Handles CDDA crashes/restarts gracefully

**Story Count:** 4-6 stories

---

### Epic 2: Agent Intelligence - Knowledge and Decision-Making

**Goal:** Enable AI to understand CDDA mechanics and make intelligent survival decisions

**Scope:**
- Knowledge base creation (mechanics, items, recipes, keybindings, survival guides)
- Context-aware knowledge retrieval (load relevant subset based on situation)
- AI decision loop (state → Claude → action → outcome)
- Goal execution system ("survive 3 days" → autonomous action sequence)
- Decision logging and observability
- 3-day survival scenario testing and refinement

**Success Criteria:**
- AI survives 3 in-game days in 80%+ of attempts
- Decisions are contextually appropriate and explainable
- Decision logs enable debugging and demo narration

**Story Count:** 4-6 stories

---

**Total Estimated Stories:** 12 stories across 2 epics (includes Story 0.1 for project initialization)

See `epic-stories.md` for detailed story breakdown with acceptance criteria.

## Out of Scope

### Explicitly Excluded from MVP (Deferred to V2+)

**Copilot Mode Features:**
- Interactive assistance while player controls game
- Real-time Q&A ("What should I craft next?", "Can I win this fight?")
- Natural language interface
- Player-specific memory (remembering YOUR world state)

**Advanced Intelligence:**
- Vector database for semantic knowledge retrieval
- Chunked planning with task-level reasoning ("gather wood" vs per-keypress)
- Adaptive learning from gameplay patterns
- Save-aware memory (AI remembers discovered locations, NPC relationships)
- Extended scenario coverage (mid-game, late-game content)

**Extended Coverage:**
- NPCs, factions, quests (social/narrative layer)
- Multiple CDDA versions support
- Complete encyclopedic knowledge (focus on core survival for MVP)
- All game systems (vehicles, mutations, bionics, labs covered only if time permits)

**User-Facing Features:**
- Distribution/packaging for end users
- Web interface ("Cursor meets CDDA" vision)
- Multi-user support or cloud deployment
- CDDA mod for direct state export (screen scraping sufficient for MVP)

**Production Concerns:**
- Cross-platform support (Linux, Windows)
- Performance optimization beyond "good enough"
- Commercial product features (accounts, payments, analytics)
- Community beta testing or feedback loops

### Preserved for Future Phases

**V2 Enhancements (3-6 months post-MVP):**
- Copilot Mode implementation
- Vector database for smarter knowledge retrieval
- Extended scenario coverage (early/mid/late game)
- CDDA mod development for cleaner state export

**V3 Vision (6-12 months):**
- "Cursor meets CDDA" web interface
- Conversational gameplay experience
- Tileset rendering (not ASCII-only)
- Platform expansion (NetHack, Dwarf Fortress)

**V4+ Moonshots:**
- Multi-player collaborative knowledge sharing
- Adaptive learning across player community
- Commercial product path (if validated)

---

## Next Steps

### Immediate: Solution Architecture Phase

This Level 2 project requires **solutioning before implementation**.

**Required Next Workflow:**
Run `3-solutioning` workflow with inputs:
- This PRD: `docs/PRD.md`
- Epic structure: `docs/epic-stories.md`
- Product Brief: `docs/product-brief-CDDAi-2025-10-12.md`
- Technical Research: `docs/technical-research-2025-10-12.md`

**Solutioning Outputs:**
- `solution-architecture.md` - Overall system design
- `tech-spec-epic-1.md` - Infrastructure implementation details
- `tech-spec-epic-2.md` - Agent intelligence implementation details

### Development Preparation Checklist

**Architecture & Design:**
- [ ] Run solutioning workflow (REQUIRED)
- [ ] Review and approve solution architecture
- [ ] Validate technical feasibility of hybrid approach
- [ ] Identify integration risks and mitigation strategies

**External Dependencies Setup Sequence:**

**Pre-Development (User Tasks):**
1. [ ] **[USER]** Install CDDA latest stable release
   - Download from https://cataclysmdda.org/
   - Verify launches correctly in terminal: `/path/to/cataclysm-tiles`
   - Note absolute path for pexpect configuration
2. [ ] **[USER]** Verify Claude Code CLI access
   - Test with simple query to confirm API access works
   - Document any authentication tokens or configuration needed

**Day 0: Project Initialization (Story 0.1):**
3. [ ] **[DEV]** Initialize Git repository and project structure
   - Create: `src/`, `tests/`, `data/`, `docs/`, `logs/`
   - Add `.gitignore` for Python, macOS, IDE files
4. [ ] **[DEV]** Set up Python development environment
   - Install Python 3.8+ (verify: `python3 --version`)
   - Create virtual environment: `python3 -m venv venv`
   - Activate: `source venv/bin/activate`
5. [ ] **[DEV]** Install base dependencies
   - `pip install pexpect`
   - Create `requirements.txt` for tracking
6. [ ] **[DEV]** Create foundational documentation
   - README.md (project description, setup, usage)
   - DEVELOPMENT.md (architecture, structure, conventions)

**Dependency Validation:**
- [ ] CDDA launches from command line without errors
- [ ] Python virtual environment activated
- [ ] pexpect imports successfully: `python -c "import pexpect; print(pexpect.__version__)"`
- [ ] Claude Code CLI responds to test queries
- [ ] Project structure matches Story 0.1 specification

**Responsibility Assignment:**
- **[USER]** = Human-only tasks (external software installation, account validation)
- **[DEV]** = Developer/agent implementation tasks (code, configuration, project setup)

**Knowledge Base Preparation:**
- [ ] Extract CDDA JSON data files (items, recipes, monsters)
- [ ] Curate 2-3 high-quality survival guides
- [ ] Structure knowledge for easy retrieval
- [ ] Test knowledge retrieval with sample queries

**Implementation Phases:**
- [ ] Phase 1: POC (Days 1-3) - Basic terminal control
- [ ] Phase 2: Core Loop (Days 4-7) - Decision loop working
- [ ] Phase 3: Survival Demo (Days 8-14) - 3-day survival achieved
- [ ] Phase 4: Demo Video (Days 15-17) - Record and narrate

## Document Status

- [x] Goals and context validated with stakeholder (Adrian)
- [x] All functional requirements reviewed and scoped for MVP
- [x] User journey covers primary persona (agency stakeholder)
- [x] Epic structure approved for phased delivery (2 epics, 12 stories)
- [x] Minor recommendations addressed (Story 0.1 added, dependency sequence documented, KB validation checkpoint)
- [ ] Ready for architecture phase (pending solutioning workflow)

_Note: Technical decisions documented in ADR-001 (technical-research-2025-10-12.md) - pexpect selected for terminal I/O_

---

_This PRD adapts to project level Level 2 - providing focused requirements for small system without enterprise overhead._
