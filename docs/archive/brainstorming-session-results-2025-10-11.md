# Brainstorming Session Results

**Session Date:** 2025-10-11
**Facilitator:** Strategic Business Analyst Mary
**Participant:** Adrian

## Executive Summary

**Topic:** AI Assistant/Agent System for Cataclysm Dark Days Ahead (CDDA)

**Session Goals:** Explore how to connect Claude Code to CDDA terminal interface; Design dual-mode system (Copilot for assistive watching/suggesting and Agent for autonomous play with user direction); Solve the AI training/knowledge problem for CDDA mechanics, controls, and strategies; Address the learning curve challenge that makes CDDA difficult for new players

**Techniques Used:** First Principles Thinking, SCAMPER Method, What If Scenarios (brief), Morphological Analysis

**Total Ideas Generated:** 40+ architectural decisions, features, and system configurations

### Key Themes Identified:

1. **Hybrid Architecture at Every Layer** - Data capture, knowledge system, storage, retrieval, and execution all benefit from hybrid approaches reflecting CDDA's dual nature (structured yet complex, stable yet evolving)

2. **Knowledge Over Perception** - The core challenge is understanding game state meaning and strategy, not just capturing game data

3. **Progressive Ambition** - Start focused with Agent-only 3-day survival demo, but architect for expansion to Copilot mode, full coverage, and "Cursor meets CDDA" vision

4. **Agency Showcase Value** - Project demonstrates novel AI integration capabilities and technical problem-solving for portfolio

5. **Breakthrough Vision** - "Cursor meets CDDA" conversational gameplay interface as north star for V2+

## Technique Sessions

### Technique 1: First Principles Thinking (Creative/Deep) - 25 min

**Goal:** Strip away assumptions and rebuild from fundamental truths

**Core Truths Identified:**
- CDDA is turn-based → AI has infinite decision time (no reaction speed requirement)
- Game state exists in structured JSON + ASCII visual representation
- 414+ keybindings create massive "what button?" cognitive load
- Knowledge expires with version updates → must target specific stable release
- Core challenge is **Understanding & Deciding** (not Perceiving or Executing)

**Fundamental Architecture Discovered:**

**1. Data Interface: Hybrid**
- ASCII screen capture (what player sees - immediate visual context)
- JSON game state access (ground truth - complete structured data)
- Provides redundancy and validation

**2. Knowledge System: Hybrid Base + Learning**
- Static base knowledge layer (version-locked):
  - Game mechanics database (crafting, combat, survival)
  - Control mappings (414 keybindings → actions)
  - Item/monster/recipe data (from JSON + wiki)
  - Strategic guides (early/mid/late game priorities)
- Adaptive learning layer:
  - Gameplay observations (what worked/failed)
  - Version-specific quirks (bugs, balance changes)
  - Player preference patterns (playstyle adaptation)
  - Contextual success rates (situation → action → outcome)

**3. Storage Architecture: Hybrid**
- **Context Window (~200K tokens):**
  - Current game state snapshot
  - Immediate objectives
  - Recent action history (last 10-20 turns)
  - Active knowledge subset (relevant to current situation)
  - Core decision-making rules
- **External Storage (unlimited):**
  - Complete knowledge base (mechanics, items, recipes, monsters)
  - Full keybinding database (414 commands)
  - Strategic guides library
  - Gameplay history and learning data
  - Version metadata

**4. Knowledge Retrieval: Semantic/AI**
- Vector database with embedding-based search
- Flow: Game state → Embed current situation → Query vector DB → Retrieve top-K relevant knowledge → Load into context
- Handles nuanced situations better than rule-based retrieval

**5. Execution Model: Hybrid**
- Long-running session during active play (maintains conversational context)
- Checkpoint/resume capability (cost management during idle periods)
- **Agent Mode Loop:** Game outputs state → System processes → Claude decides → Send keypress → Log outcome → Repeat
- **Copilot Mode:** Player plays → System watches state changes → Claude available for questions → Player asks → Claude answers with context

**Key Insight:** Every layer is hybrid because CDDA's nature demands both structure (stable game mechanics) and adaptability (version changes, player preferences, emergent situations)

---

### Technique 2: SCAMPER Method (Structured) - 20 min

**Goal:** Systematically innovate through 7 lenses (Substitute, Combine, Adapt, Modify, Put to other uses, Eliminate, Reverse)

**Ideas Generated:**

**S - SUBSTITUTE:**
- CDDA mod for direct state export (cleaner than screen scraping)
- Game's own JSON structures as primary knowledge base (version-accurate, dev-maintained)
- AI-generated strategies from expert playthroughs (enhancement, not substitute)

**C - COMBINE:**
- **MVP:** Knowledge base + save file integration (AI remembers YOUR world - mapped areas, NPCs, discoveries)
- **V2 Vision: "Cursor meets CDDA"**
  - Web interface with tileset rendering
  - Conversational AI chat interface
  - Seamless dual control (player or agent)
  - "Vibe CDDA" - accessible, AI-augmented experience
  - Transforms hardcore roguelike into conversational gameplay

**A - ADAPT:**
- (Explored various domains, none selected for current vision)

**M - MODIFY:**
- **Chunked planning for Agent** - Think in tasks/goals ("gather wood") not individual keypresses
- **Extended observation window** - Analyze last 100 turns for pattern recognition and learning

**P - PUT TO OTHER USES:**
- **Portfolio showcase for AI dev agency** - Demonstrates AI integration expertise and novel problem-solving

**E - ELIMINATE:**
- **Target latest stable release only** - No version compatibility for MVP (simplifies knowledge gathering)

**R - REVERSE/REARRANGE:**
- (Explored various reversals, none selected for current vision)

**Key Insight:** SCAMPER revealed clear MVP scope (save-aware knowledge, chunked planning, single version) and compelling V2 vision (conversational web interface - "Cursor meets CDDA")

---

### Technique 3: What If Scenarios (Creative) - 5 min

**Goal:** Explore radical possibilities by questioning constraints

**Result:** Explored various provocative scenarios (unlimited training data, self-modifying game, AI dreaming/simulation, zero documentation, real-time reasoning explanation, collaborative AI). None resonated with current vision. Skipped to next technique.

---

### Technique 4: Morphological Analysis (Deep) - 15 min

**Goal:** Systematically explore all parameter combinations to find optimal system configuration

**System Parameters Analyzed:**

| Parameter | Selected Option | Rationale |
|-----------|----------------|-----------|
| **Data Capture** | Hybrid ASCII+JSON (potential CDDA mod) | Redundancy and validation |
| **Knowledge Source** | Hybrid all sources | Game JSON + human guides + AI-generated enhancements |
| **Storage Strategy** | Hybrid context+external | Balance performance with capacity |
| **Decision Granularity** | Per task/goal (chunked) | Efficient, human-like planning |
| **Control Mode** | Dual mode (Copilot + Agent) | Flexibility for different use cases |
| **MVP Scope** | Complete mechanics coverage | Full capability demo (excluding NPCs/factions/quests) |
| **Knowledge Retrieval** | Semantic/vector search | Handles CDDA's complexity |

**MVP Scope Refinement:**

**Included Systems:**
- Survival mechanics (hunger, thirst, temperature, health, sleep)
- Combat systems
- Crafting progression (tools, weapons, armor, equipment)
- Base building and construction
- Vehicles (repair, modification, driving)
- Resource gathering (scavenging, foraging, harvesting)
- Medical systems
- Mutations and bionics
- Labs and endgame content
- Weather and seasons

**Excluded from MVP:**
- NPCs, factions, quests (social/narrative layer)

**Coverage Strategy: Proven Capability**
- Test with representative scenarios from each game phase (early/mid/late)
- Prove system architecture works across full lifecycle
- Avoid encyclopedic knowledge requirement
- Demonstrate capability without complete coverage

**Key Insight:** Configuration reveals this is a comprehensive MVP targeting the mechanical/systems layer of CDDA, proven through cross-phase scenario testing rather than exhaustive content coverage.

---

## Idea Categorization

### Immediate Opportunities

_Ideas ready to implement now for MVP (2-4 weeks)_

**Core Infrastructure:**
- ASCII screen capture system (prove perception layer works)
- Basic JSON parsing (read save files and game data files)
- Target latest stable release only (simplify knowledge gathering)
- Simple knowledge base (game's JSON data + 2-3 key survival guides)
- Basic keyword/rule-based retrieval (defer vector DB complexity)

**Core Functionality:**
- Agent mode ONLY (prove autonomous play first)
- Per-action decision making (simpler to debug than chunked planning)
- Single impressive demo scenario: "Survive first 3 days from shelter start"

**Strategic Value:**
- Fast path to working demo for agency showcase
- "Watch AI autonomously play and survive CDDA" is compelling proof of capability
- Validates core architecture before investing in enhancements

### Future Innovations

_Ideas for V2 (next 3-6 months after MVP validation)_

**Enhanced Intelligence:**
- Semantic/vector search for knowledge retrieval (smarter context loading)
- Chunked planning with task-level reasoning (more efficient Agent)
- Save-aware knowledge system (AI remembers YOUR specific world state)
- Extended observation window for pattern learning (analyze last 100 turns)
- AI-generated strategies from expert gameplay analysis

**User Features:**
- Copilot mode implementation (answer questions while player controls)
- Representative scenario testing across all game phases (early/mid/late game)
- CDDA mod development for direct state export (cleaner than screen scraping)
- Complete mechanics coverage (all survival/crafting/combat/vehicle systems)

**Strategic Value:**
- Makes system smarter and more capable
- Proves scalability beyond initial demo
- Builds toward comprehensive product

### Moonshots

_Ambitious, transformative long-term vision (V3+)_

**"Cursor meets CDDA" Vision:**
- Web-based interface with tileset rendering
- Conversational AI chat interface for gameplay
- Seamless mode switching (player control ↔ agent control)
- "Vibe CDDA" experience - accessible, AI-augmented roguelike

**Advanced Capabilities:**
- Complete adaptive learning layer (self-improving through gameplay)
- Full game coverage across all systems and scenarios
- Platform for other roguelikes (NetHack, Dwarf Fortress, etc.)
- Multi-player collaborative knowledge sharing

**Strategic Value:**
- Transforms CDDA accessibility (hardcore → casual-friendly)
- Demonstrates cutting-edge AI gaming integration
- Potential product/platform play beyond agency showcase

### Insights and Learnings

_Key realizations from the session_

**Major Themes Identified:**

1. **"Hybrid Everything"** - Every architectural decision converged on hybrid approaches (data capture, knowledge system, storage, execution). This isn't coincidence - it reflects CDDA's fundamental nature: structured yet complex, stable yet evolving.

2. **"Perception vs Understanding Gap"** - The technical challenge isn't capturing game state (perception) - it's knowing what that state means and how to respond (understanding). Knowledge architecture is the core innovation challenge.

3. **"Progressive Ambition Pattern"** - Start focused (Agent-only, 3-day survival demo) but architect for expansion (Copilot mode, full coverage, web interface). Build foundation that scales.

4. **"Version as Hard Constraint"** - CDDA's active development means knowledge expires. Targeting single stable release for MVP is pragmatic scoping that simplifies knowledge gathering dramatically.

5. **"Showcase Over Product"** - This project's primary value (initially) is portfolio demonstration of novel AI integration capabilities for the agency, not building a commercial product.

**Breakthrough "Aha Moment":**

**"Cursor meets CDDA"** - Emerged during SCAMPER Combine technique. This vision reframes the entire project from "AI that plays a game" to "conversational interface for experiencing a game." Instead of watching an AI play or getting tips while you play, imagine PLAYING through conversation - seamlessly blending chat, strategy discussion, and gameplay. This is the long-term north star that makes the project compelling and unique.

**Surprising Connections:**

- Turn-based nature of CDDA perfectly suits AI decision-making (infinite think time)
- Game's JSON architecture is a gift - structured data already exists for knowledge base
- Agency showcase value aligns with ambitious scope (full capability demo, not toy)
- Hybrid architecture at every layer isn't complexity - it's the natural solution to CDDA's dual nature

## Action Planning

### Top 3 Priority Ideas

#### #1 Priority: Build MVP Agent (3-day survival demo)

- **Rationale:** This is the core proof of concept - "AI autonomously plays CDDA and survives" is the fundamental value proposition. Without this working, nothing else matters for the agency showcase.

- **Next steps:**
  1. Define success criteria (what does "survive 3 days" mean exactly - shelter, food, water, no death?)
  2. Build control loop (game state → Claude decision → keypress execution)
  3. Test and iterate on decision-making logic
  4. Record demo video for agency showcase

- **Sub-task breakdown:**
  - Screen capture working: 2-3 days
  - JSON parsing working: 2-3 days
  - Basic control loop (send keypresses): 1-2 days
  - Claude integration + decision logic: 3-5 days
  - Testing and debugging: 3-7 days

- **Resources needed:**
  - Development time (coding effort)
  - Claude API access (via Claude Code - already available)
  - CDDA latest stable installed
  - Testing environment

- **Timeline:** 2-3 weeks estimated for working (though rough) Agent that can attempt the demo

#### #2 Priority: Create base knowledge system

- **Rationale:** Claude needs to understand CDDA mechanics, items, recipes, and survival strategies to make intelligent decisions. Without knowledge, Agent will fail randomly regardless of infrastructure quality.

- **Next steps:**
  1. Extract game JSON data (items, recipes, monsters from CDDA installation files)
  2. Find and curate 2-3 high-quality survival guides (CDDA wiki, Reddit guides, YouTube video transcripts)
  3. Structure knowledge for easy retrieval (simple files/folders organization for MVP - defer vector DB)
  4. Validation test: Can Claude answer "what do I need to craft a stone axe?" using this knowledge base?

- **Resources needed:**
  - CDDA installation (to access game's JSON data files)
  - Research time to find and curate quality guides
  - Basic file organization and structuring

- **Timeline:** 3-5 days

#### #3 Priority: Establish technical infrastructure (screen capture + JSON parsing)

- **Rationale:** Need reliable game state capture before Agent can make any decisions. This is the perception layer foundation - if you can't see the game state accurately, nothing else works.

- **Next steps:**
  1. Research terminal screen capture methods (tmux capture? terminal emulator API? OCR from screenshots?)
  2. Build ASCII parser (convert terminal screen buffer to structured data)
  3. Build JSON reader (parse save files and game data files)
  4. Build keypress sender (programmatically control CDDA input)
  5. Test reliability and edge cases

- **Resources needed:**
  - Terminal/system programming knowledge
  - Time for technical research and prototyping
  - Testing and debugging time

- **Timeline:** 1-2 weeks

## Reflection and Follow-up

### What Worked Well

- First Principles technique established solid architectural foundation (hybrid approach at every layer)
- SCAMPER's "Combine" lens sparked breakthrough "Cursor meets CDDA" vision
- Efficient decision-making - clear instincts on what to pursue vs skip
- Research phase on CDDA provided necessary context for informed brainstorming
- Morphological Analysis clarified complete system configuration

### Areas for Further Exploration

- Technical implementation details for screen capture and terminal control
- Knowledge base structuring and retrieval optimization strategies
- Success metrics definition for Agent performance
- V2 feature prioritization after MVP validation
- Web interface architecture for "Cursor meets CDDA" vision

### Recommended Follow-up Techniques

- **Technical Architecture Workshop** - Deep dive on infrastructure implementation details
- **Risk Analysis** - Identify potential blockers and mitigation strategies
- **User Journey Mapping** - Design the experience flow for both Agent and Copilot modes
- **Prototype Planning** - Create detailed sprint plan for MVP development

### Questions That Emerged

- What terminal screen capture method will be most reliable?
- How to structure knowledge for optimal retrieval without vector DB?
- What constitutes "success" for the 3-day survival demo?
- How much CDDA knowledge is minimum viable for Agent decisions?
- Should infrastructure (Priority #3) be built before Agent (Priority #1)?

### Next Session Planning

- **Suggested topics:**
  - Technical architecture deep dive and implementation planning
  - Create detailed MVP specification document
  - Risk assessment and mitigation planning
  - Knowledge base curation strategy

- **Recommended timeframe:** Within 1-2 weeks (before starting development)

- **Preparation needed:**
  - Install CDDA latest stable and explore file structure
  - Research terminal capture libraries/tools
  - Identify 3-5 candidate survival guides for knowledge base

---

_Session facilitated using the BMAD CIS brainstorming framework_
