# Product Brief: CDDAi

**Date:** 2025-10-12
**Author:** Adrian
**Status:** Draft for PM Review

---

## Executive Summary

**CDDAi** is an AI-powered assistant system that makes Cataclysm: Dark Days Ahead (CDDA) - a notoriously complex hardcore roguelike - accessible to casual players through intelligent AI guidance. The system operates in two modes: **Agent Mode** (AI plays autonomously with user direction) and **Copilot Mode** (AI assists while player controls). The MVP focuses on proving the core value proposition: an AI agent that can autonomously survive the critical first 3 days of CDDA gameplay.

**The Problem:** CDDA is an incredibly deep survival roguelike with 414+ keybindings and complex interlocking systems. New players face overwhelming cognitive load and typically abandon the game before experiencing its depth. The hardcore roguelike genre remains inaccessible to casual players who might enjoy it with proper guidance.

**The Solution:** CDDAi bridges the accessibility gap by providing an AI companion that understands CDDA's mechanics, controls, and strategies. The AI can either play autonomously (demonstrating optimal strategies) or assist the player (answering questions and providing guidance). This transforms CDDA from "impenetrable" to "approachable."

**Target Market:** New and casual players intimidated by CDDA's complexity, plus the broader roguelike community seeking AI-augmented gameplay experiences.

**Strategic Value:** Beyond the product itself, CDDAi serves as a portfolio showcase for AI development capabilities - demonstrating novel AI integration, complex state management, and real-time decision-making in a challenging domain.

---

## Problem Statement

### The Accessibility Crisis in Hardcore Roguelikes

**Current State:** Cataclysm: Dark Days Ahead (CDDA) is one of the deepest, most complex survival roguelikes ever created. It offers hundreds of hours of engaging gameplay with intricate crafting, combat, base-building, and survival mechanics. However, this depth comes at a severe cost to accessibility.

**Quantified Pain Points:**

1. **Cognitive Overload:** 414+ keybindings create massive "what button do I press?" friction for new players
2. **Knowledge Barrier:** Complex interlocking systems (hunger/thirst/temperature/health/sleep/morale) require deep understanding before players can survive even one in-game day
3. **Steep Learning Curve:** New players typically die repeatedly in the first few hours without understanding why, leading to frustration and abandonment
4. **Opportunity Cost:** Players who might love CDDA's depth never experience it because they bounce off the initial difficulty wall

**Why Existing Solutions Fall Short:**

- **Text wikis and guides:** Overwhelming information density, hard to apply in real-time gameplay
- **YouTube tutorials:** Passive learning, not contextual to player's current situation
- **Community Discord help:** Not real-time, requires context switching, not integrated into gameplay
- **In-game tutorial:** Minimal and insufficient for the complexity

**Impact:** The hardcore roguelike genre remains a niche enthusiasm for dedicated players, excluding casual gamers who would enjoy the depth if they could access it. CDDA specifically has one of the harshest onboarding experiences in gaming.

**Why Now:** Recent advances in AI (Claude, GPT-4) enable contextual, real-time assistance that can bridge the knowledge gap. AI can now understand complex game states and provide intelligent guidance - something impossible with traditional approaches.

---

## Proposed Solution

### AI-Powered Companion for CDDA Gameplay

**Core Approach:** CDDAi integrates a large language model (Claude) directly into the CDDA gameplay experience, creating an intelligent companion that understands game mechanics, observes game state in real-time, and provides contextual assistance or autonomous play.

**How It Works:**

1. **Game State Perception:** Hybrid data capture combining ASCII terminal screen capture and JSON game state parsing - the AI sees what you see plus structured game data
2. **Knowledge System:** AI is equipped with comprehensive CDDA knowledge base including mechanics, items, recipes, crafting trees, survival strategies, and the 414 keybindings mapped to actions
3. **Intelligent Decision-Making:** AI uses Claude's reasoning capabilities to analyze current situation, identify priorities, and recommend or execute optimal actions
4. **Dual-Mode Operation:**
   - **Agent Mode:** AI plays autonomously with high-level direction from user ("survive 3 days", "find a vehicle", "raid the hospital")
   - **Copilot Mode:** Player controls the game, AI watches state changes and answers questions contextually ("what should I craft next?", "is this fight winnable?")

**Key Differentiators:**

- **Context-Aware Intelligence:** Unlike static guides, AI understands YOUR specific game state and provides personalized recommendations
- **Real-Time Integration:** Assistance happens in the moment, not via external resources
- **Demonstrate & Teach:** Agent mode shows optimal play patterns, helping players learn by observation
- **Adaptive Learning:** System learns from gameplay patterns to improve recommendations over time (V2 feature)

**Why This Succeeds:**

- **Turn-Based Advantage:** CDDA's turn-based nature gives AI infinite decision time - no reaction speed required
- **Structured Data:** Game's JSON architecture provides ground truth for reliable state understanding
- **Proven AI Capabilities:** Claude excels at complex reasoning, strategy, and contextual decision-making
- **Progressive Enhancement:** Start with basic agent functionality, evolve toward sophisticated copilot and conversational gameplay

---

## Target Users

### Primary User Segment

**Profile: The Interested but Intimidated Gamer**

**Demographics:**
- Age: 25-40
- Gaming experience: Moderate to high (plays strategy games, RPGs, simulation games)
- Technical comfort: Comfortable with complex games, but not masochistic about difficulty
- CDDA experience: Heard about it, maybe tried it once or twice, bounced off the complexity

**Current Behavior:**
- Watches CDDA content on YouTube/Twitch with interest but doesn't play themselves
- Plays more accessible roguelikes (Hades, FTL, Into the Breach) and wishes CDDA was approachable
- Reads about CDDA's depth on Reddit but feels daunted by the 414+ keybindings
- Has the game installed but hasn't survived past day 1-2

**Pain Points:**
- "I want to experience CDDA's legendary depth but I don't have 40 hours to learn the basics"
- "Every time I die I don't understand what I did wrong or what I should have done differently"
- "The wiki is too dense to be useful when I'm trying to play"
- "I wish someone could just show me how to survive the first week"

**Goals:**
- Experience CDDA's deep gameplay without months of trial-and-error learning
- Understand game mechanics through demonstration and contextual guidance
- Survive long enough to see the interesting mid-game content (labs, mutations, vehicles)
- Eventually become self-sufficient players who don't need AI assistance

**Value Proposition for This Segment:**
CDDAi removes the brutal learning curve, letting them experience CDDA's depth immediately. Agent mode demonstrates optimal strategies. Copilot mode provides on-demand guidance. They get to enjoy the game that's been "too hard" for them.

---

### Secondary User Segment

**Profile: AI Development Agency / Portfolio Showcase Audience**

**Demographics:**
- Potential clients for AI development services
- Technical decision-makers evaluating AI integration capabilities
- Developers and AI practitioners interested in novel applications

**Current Behavior:**
- Evaluating agencies based on demonstrated technical capabilities
- Looking for proof of complex AI integration (not just chatbots)
- Interested in real-world problem solving with AI

**Pain Points:**
- "Most AI portfolios show trivial demos or unimpressive applications"
- "I need to see evidence this agency can handle complex state management and real-time decision-making"
- "Can they integrate AI into non-standard environments?"

**Goals:**
- Evaluate technical sophistication and problem-solving approach
- See novel AI applications that go beyond standard use cases
- Assess ability to handle complex integration challenges

**Value Proposition for This Segment:**
CDDAi demonstrates advanced AI capabilities: complex state parsing, real-time decision-making, hybrid architecture patterns, knowledge system design, and non-trivial integration challenges solved. It's a compelling portfolio piece that shows serious technical depth.

---

## Goals and Success Metrics

### Business Objectives

**MVP Phase (2-3 weeks):**
1. **Technical Proof of Concept:** Demonstrate AI can autonomously play CDDA and survive 3 in-game days from shelter start
2. **Portfolio Showcase Creation:** Create compelling demo video showing Agent mode successfully navigating early-game survival
3. **Architecture Validation:** Prove hybrid architecture (ASCII+JSON, static+learning knowledge) works reliably
4. **Agency Value Delivery:** Have showcase-ready demo for client presentations within 3 weeks

**Post-MVP Phase (3-6 months):**
1. **Feature Expansion:** Implement Copilot mode for interactive assistance
2. **Community Validation:** Share with CDDA community, gather feedback on utility and accuracy
3. **Platform Extension:** Expand to representative scenarios across early/mid/late game phases
4. **Open Source Positioning:** [NEEDS CONFIRMATION] Release as open source to build community and demonstrate expertise

**Long-term Vision (6-12 months):**
1. **"Cursor meets CDDA":** Build web interface with conversational gameplay
2. **Platform Play:** Adapt framework to other complex roguelikes (NetHack, Dwarf Fortress)
3. **Product Viability:** [NEEDS CONFIRMATION] Evaluate if this becomes a product vs remaining portfolio showcase

---

### User Success Metrics

**For Primary Users (Intimidated Gamers):**
- **Time to First Success:** Reduce "time to survive 3 days" from ~10+ hours of trial-and-error to immediate (via Agent demo) or <2 hours (with Copilot assistance)
- **Learning Efficiency:** Users watching Agent mode can identify 5+ survival strategies without needing to read wiki
- **Engagement Retention:** Users who try CDDAi-assisted gameplay continue playing CDDA beyond initial session
- **Self-Sufficiency Progression:** After 10 hours with Copilot, users can play independently for basic early-game scenarios

**For Secondary Users (Agency Portfolio):**
- **Technical Credibility:** Demo generates technical questions and interest from potential clients
- **Conversation Starter:** CDDAi mentioned or showcased in 100% of agency pitches where AI integration is relevant
- **Differentiation Value:** Clients explicitly mention CDDAi as evidence of capabilities when choosing agency

---

### Key Performance Indicators (KPIs)

**MVP Success Criteria (Must Achieve):**
1. ✅ **Agent Survival Rate:** AI successfully survives 3 in-game days in 80%+ of attempts
2. ✅ **Decision Quality:** AI makes contextually appropriate decisions (no random keypresses, logical action sequences)
3. ✅ **Demo Completeness:** 5-10 minute video showing full 3-day survival with narration
4. ✅ **Technical Stability:** System runs for 3 in-game days without crashes or hangs

**Post-MVP KPIs (V2 Features):**
- **Copilot Response Accuracy:** 90%+ of AI recommendations are contextually valid and helpful
- **Knowledge Coverage:** AI can answer questions about 80%+ of early-game mechanics
- **Performance:** Agent decision latency <5 seconds per turn (turn-based allows higher latency)
- **Community Reception:** Positive feedback from CDDA community on /r/cataclysmdda or Discord

**Long-term KPIs (V3 Vision):**
- **User Adoption:** [NEEDS CONFIRMATION] X users try CDDAi within Y months of launch
- **Engagement:** [NEEDS CONFIRMATION] Average session length, return rate
- **Platform Expansion:** Framework adapted to 2+ additional roguelikes

---

## Strategic Alignment and Financial Impact

### Financial Impact

**Development Investment:**
- **Time Investment:** 2-3 weeks for MVP (solo developer)
- **Direct Costs:** Minimal - Claude API usage (~$50-200 for development and testing), existing hardware/software
- **Opportunity Cost:** [NEEDS CONFIRMATION] Time not spent on client work or other portfolio projects

**Revenue/Value Potential:**

**Direct Value (Portfolio Showcase):**
- **Client Acquisition:** Increases probability of landing AI integration projects
- **Premium Positioning:** Justifies higher rates by demonstrating advanced capabilities
- **Expected Impact:** [NEEDS CONFIRMATION] If CDDAi helps land 1 additional client contract at $50K+, ROI is 250x+ on 2-3 week investment

**Indirect Value (Strategic Options):**
- **Open Source Community:** Builds reputation and inbound interest
- **Content Creation:** Demo can be written up (blog posts, talks) generating leads
- **Platform Potential:** Framework could be adapted to consulting engagements for other game AI integration

**Break-even Analysis:**
- **MVP Investment:** ~40-60 hours of development time
- **Break-even:** Landing 1 additional consulting engagement, or generating 5+ qualified leads
- **Timeline to Break-even:** [NEEDS CONFIRMATION] Within 3-6 months of demo completion

---

### Company Objectives Alignment

[NEEDS CONFIRMATION - Assuming solo AI dev agency context]

**Primary Alignment:**
1. **Demonstrate Technical Expertise:** Showcases ability to solve complex AI integration challenges
2. **Build Portfolio Depth:** Moves beyond typical chatbot/RAG demos to novel application
3. **Establish Thought Leadership:** Positions as innovator in AI gaming applications
4. **Generate Inbound Interest:** Creates conversation starters for business development

**Strategic Value:**
- Differentiates from competitors who show standard AI implementations
- Provides concrete proof of: state management, real-time decision-making, hybrid architecture design, knowledge system engineering
- Scalable showcase - framework can be discussed even if client isn't in gaming

---

### Strategic Initiatives

**Initiative 1: Portfolio Excellence**
- **Alignment:** CDDAi is a flagship portfolio piece demonstrating advanced AI capabilities
- **Impact:** Moves portfolio from "competent" to "innovative"

**Initiative 2: Niche Expertise Development**
- **Alignment:** Establishes expertise in AI for gaming/complex systems
- **Impact:** Opens market segment with limited competition (AI gaming integration)

**Initiative 3: Open Source Contribution Strategy**
- **Alignment:** [NEEDS CONFIRMATION] If agency strategy includes open source for reputation building
- **Impact:** Builds community credibility, generates attribution/backlinks, creates inbound pipeline

**Initiative 4: Content Marketing & Thought Leadership**
- **Alignment:** Demo provides rich material for blog posts, talks, case studies
- **Impact:** SEO value, conference speaking opportunities, technical credibility

---

## MVP Scope

### Core Features (Must Have)

**1. Terminal I/O Infrastructure**
- **ASCII screen capture:** Read terminal display to capture visual game state
- **JSON game state parsing:** Read CDDA save files and data files for structured information
- **Keypress automation:** Programmatically send keypresses to control CDDA
- **Technology:** pexpect library for terminal control (selected via technical research)
- **Status:** Infrastructure research complete, ready for implementation

**2. Base Knowledge System**
- **Game mechanics database:** Core survival mechanics (hunger, thirst, health, temperature, sleep)
- **Keybinding mappings:** 414 keybindings mapped to actions
- **Item/recipe data:** Essential items and crafting recipes from game JSON files
- **Strategic guides:** 2-3 curated survival guides for early-game priorities
- **Format:** Simple file-based knowledge base (defer vector DB complexity for MVP)

**3. Agent Mode (Autonomous Play)**
- **Core decision loop:** Game state → Claude analysis → Action selection → Keypress execution → State update
- **Decision granularity:** Per-action decisions (simpler than chunked planning for MVP)
- **Scenario:** "Survive first 3 days from shelter start"
- **Capabilities required:**
  - Basic movement and exploration
  - Resource gathering (food, water, basic items)
  - Inventory management
  - Threat avoidance (zombies, basic dangers)
  - Shelter maintenance
  - Time management (sleep, rest)

**4. Logging and Observability**
- **Decision logging:** Record AI reasoning for each action
- **State snapshots:** Track game state changes over time
- **Debugging support:** Enable troubleshooting of decision quality
- **Demo preparation:** Logs feed into narrated demo video

**5. Demo Video Creation**
- **Length:** 5-10 minutes
- **Content:** Complete 3-day survival run with narration
- **Narration:** Explain AI decision-making process and strategies
- **Format:** Screen recording + voiceover suitable for portfolio showcase

---

### Out of Scope for MVP

**Explicitly Excluded (Defer to V2+):**

1. **Copilot Mode:** Interactive assistance while player controls (V2 feature)
2. **Vector Database:** Semantic knowledge retrieval (V2 enhancement)
3. **Chunked Planning:** Task-level reasoning vs per-action decisions (V2 enhancement)
4. **Save-aware Memory:** AI remembers YOUR specific world state (V2 feature)
5. **Extended Scenarios:** Beyond 3-day survival (mid-game, late-game scenarios in V2)
6. **NPCs, Factions, Quests:** Social/narrative layer excluded entirely for MVP
7. **Adaptive Learning:** Pattern recognition and self-improvement (V2 feature)
8. **Web Interface:** "Cursor meets CDDA" vision (V3+ moonshot)
9. **Multiple Versions:** Support only latest stable CDDA release for MVP
10. **Complete Coverage:** Focus on core survival, not encyclopedic knowledge

**Why These Are Excluded:**
- **Speed to Demo:** MVP focuses on fastest path to working showcase (2-3 weeks)
- **Risk Reduction:** Prove core concept before investing in enhancements
- **Complexity Management:** Per-action decisions + simple knowledge base = debuggable system
- **Strategic Focus:** Agent survival demo is the compelling portfolio showcase

---

### MVP Success Criteria

**Definition of "Done" for MVP:**

1. ✅ **Core Infrastructure Working:**
   - pexpect captures screen and sends keypresses reliably
   - JSON parsing extracts relevant game state data
   - System can run for 3+ in-game days without crashes

2. ✅ **Knowledge Base Functional:**
   - Claude can access mechanics, items, recipes, keybindings
   - Knowledge retrieval works for common early-game scenarios
   - AI can answer "what do I need to craft X?" type questions

3. ✅ **Agent Survival Achieved:**
   - AI survives 3 in-game days in 80%+ of attempts
   - Character has food, water, shelter maintained
   - No death from preventable mistakes

4. ✅ **Decision Quality Validated:**
   - Actions are contextually appropriate (no random behavior)
   - AI demonstrates basic survival strategies (food gathering, danger avoidance)
   - Decisions are explainable (logged reasoning makes sense)

5. ✅ **Demo Video Complete:**
   - 5-10 minute video showing successful 3-day survival
   - Narration explains AI decision-making process
   - Production quality suitable for client presentations
   - Compelling showcase of AI capabilities

**Success Metrics:**
- **Technical:** 80%+ survival rate, <5 crashes per 100 turns, decision latency <5 sec
- **Portfolio:** Demo generates interest/questions in 100% of showings
- **Timeline:** Complete within 2-3 weeks from start

---

## Post-MVP Vision

### Phase 2 Features (V2: 3-6 months post-MVP)

**Enhanced Intelligence Layer:**

1. **Copilot Mode Implementation**
   - Player controls CDDA, AI watches state changes
   - Real-time Q&A: "What should I craft next?", "Can I win this fight?"
   - Contextual suggestions based on current game state
   - Natural language interaction via chat interface

2. **Semantic Knowledge Retrieval**
   - Vector database with embedding-based search
   - Smarter context loading based on situation
   - Handles nuanced scenarios better than keyword matching
   - Reduces hallucinations via better knowledge grounding

3. **Chunked Planning & Task Reasoning**
   - AI thinks in tasks/goals ("gather wood", "find vehicle") not individual keypresses
   - More efficient decision-making
   - Human-like strategic thinking
   - Enables more complex scenarios

4. **Save-Aware Memory System**
   - AI remembers YOUR specific world: mapped areas, NPC relationships, discovered locations
   - Personalized recommendations based on your progression
   - Long-term strategy tracking across sessions
   - "Remember when we found that military bunker? Let's go back."

5. **Extended Scenario Coverage**
   - Early-game scenarios (shelter start, wilderness start, lab start)
   - Mid-game scenarios (vehicle building, base establishment, lab raids)
   - Late-game scenarios (endgame content, mutations, bionics)
   - Prove architecture scales across full game lifecycle

6. **Complete Mechanics Coverage**
   - Vehicles (repair, modification, driving)
   - Medical systems (diseases, injuries, treatment)
   - Mutations and bionics (character enhancement paths)
   - Construction and base-building (fortification strategies)
   - Weather and seasonal survival

**User Experience Enhancements:**

7. **CDDA Mod for Direct State Export**
   - Cleaner than screen scraping
   - More reliable state capture
   - Reduced parsing complexity
   - Better performance

8. **Extended Observation Window**
   - Analyze last 100 turns for pattern learning
   - "You tend to forget to eat - let me remind you"
   - Adaptive to player's patterns and mistakes

9. **AI-Generated Strategy Guides**
   - Analysis of expert gameplay creates new strategic knowledge
   - Self-improving knowledge base
   - Stays current with meta strategies

---

### Long-term Vision (V3+: 6-12 months)

**"Cursor meets CDDA" - Conversational Gameplay Interface**

The breakthrough vision: Transform CDDA from "hardcore terminal game" to "conversational gameplay experience."

**Core Concept:**
- Web-based interface with tileset rendering (visual, not ASCII-only)
- Conversational AI chat as primary interface
- Seamless mode switching: "AI, take over for a bit" ↔ "I'll handle this"
- Natural language commands: "Let's find a vehicle and head to the nearest town"
- Strategic discussion: "What's our best path to mutations?" (AI explains options)
- **"Vibe CDDA":** Accessible, AI-augmented roguelike experience

**Why This Is Transformative:**
- Removes the 414-keybinding barrier entirely
- Makes CDDA playable via conversation
- Blends learning and playing seamlessly
- Casual-friendly while retaining depth
- Novel gaming interface paradigm

**Technical Components:**
- Web frontend with tileset graphics
- Real-time chat interface (WebSocket)
- Natural language parsing → game commands
- Dual control system (human or AI)
- Session management and persistence

---

### Expansion Opportunities

**1. Platform for Other Roguelikes**
- **NetHack:** Similar complexity, different mechanics
- **Dwarf Fortress:** Ultimate complexity target
- **Angband, ToME, Stone Soup:** Other traditional roguelikes
- **Framework Value:** CDDAi architecture adapts to any complex, state-heavy game

**2. Commercial Product Path**
- **Freemium Model:** Free agent demo, paid copilot features
- **Subscription:** Ongoing AI assistance for $5-10/month
- **Market Size:** [NEEDS RESEARCH] Roguelike community size, willingness to pay

**3. Consulting Service Offering**
- **"AI Integration for Games":** CDDAi proves capabilities
- **Target Clients:** Indie game studios, educational game developers
- **Use Case:** "We integrated AI into one of the hardest games - imagine what we can do for yours"

**4. Open Source Platform + Consulting**
- Release core framework as open source
- Build community and contributions
- Monetize via: consulting, custom implementations, premium features, support contracts

**5. Educational Applications**
- **AI Teaching Tool:** Demonstrate state management, decision-making, knowledge systems
- **Game AI Course Material:** Complex, real-world case study
- **Research Platform:** Academic research on AI gaming agents

**6. Multi-Player Collaborative Knowledge**
- Community-contributed strategies
- Shared knowledge base across players
- "Hive mind" of CDDA expertise
- Social features around AI-assisted gameplay

---

## Technical Considerations

### Platform Requirements

**Target Platform (MVP):**
- **Operating System:** macOS (Darwin 25.0.0)
- **CDDA Version:** Latest stable release only (version compatibility deferred to V2+)
- **Runtime Environment:** Terminal-based (CDDA runs in terminal emulator)
- **Development Environment:** Python 3.x

**Deployment Context:**
- **MVP:** Local development/demo on macOS
- **Post-MVP:** [NEEDS CONFIRMATION] Linux support, cloud deployment for web interface

**User Requirements:**
- **MVP:** Solo developer (Adrian) running locally
- **V2:** [NEEDS CONFIRMATION] Distribution to casual players - packaging/installation complexity TBD
- **V3:** Web-based - no local installation required

---

### Technology Preferences

**Terminal I/O Layer:**
- **Selected:** `pexpect` (Python automation library for terminal control)
- **Rationale:** Highest weighted score (19/20) in technical research - excellent docs, mature, reliable
- **Alternatives Evaluated:** PTY/ptyprocess, tmux+libtmux, pyte+PTY
- **Decision Documented:** See ADR-001 in `docs/technical-research-2025-10-12.md`

**AI/LLM Layer:**
- **Primary:** Claude (Anthropic) via Claude Code CLI
- **Context Window:** ~200K tokens (sufficient for game state + knowledge subset)
- **API Access:** Already available via existing Claude Code setup
- **Cost Management:** Checkpoint/resume capability for long sessions

**Knowledge Storage:**
- **MVP:** File-based knowledge base (JSON files, markdown guides)
- **V2:** Vector database (e.g., Chroma, Pinecone, Weaviate) for semantic search
- **Rationale:** Simple file structure sufficient for MVP, defer vector DB complexity

**Programming Language:**
- **Primary:** Python 3.x
- **Rationale:** Best ecosystem for terminal automation (pexpect), AI integration, rapid prototyping

**Game Data Access:**
- **JSON Parsing:** Python `json` module for CDDA data files
- **ASCII Parsing:** Custom parser for terminal screen buffer
- **Save File Access:** Read-only for MVP (no game state modification)

**Development Tools:**
- **Version Control:** Git (repository already initialized)
- **Documentation:** Markdown files in `docs/` folder
- **Project Management:** BMM workflows and todos

---

### Architecture Considerations

**Hybrid Architecture Pattern (Core Design Philosophy):**

Every architectural layer uses hybrid approaches to balance CDDA's dual nature (structured yet complex, stable yet evolving):

**1. Data Capture: Hybrid ASCII + JSON**
- **ASCII screen capture:** Visual context (what player sees)
- **JSON game state:** Structured ground truth (complete data)
- **Why Both:** Redundancy, validation, richer context for AI decisions

**2. Knowledge System: Hybrid Static + Learning**
- **Static Base Layer (MVP):**
  - Game mechanics database
  - Keybinding mappings (414 commands → actions)
  - Item/recipe data from game JSON
  - Curated survival guides
- **Adaptive Learning Layer (V2):**
  - Gameplay observations (what worked/failed)
  - Version-specific quirks
  - Player preference patterns
  - Contextual success rates

**3. Storage: Hybrid Context + External**
- **Context Window (~200K tokens):**
  - Current game state snapshot
  - Immediate objectives
  - Recent action history (last 10-20 turns)
  - Active knowledge subset (relevant to current situation)
  - Core decision-making rules
- **External Storage:**
  - Complete knowledge base
  - Full keybinding database
  - Strategic guides library
  - Gameplay history and learning data

**4. Knowledge Retrieval:**
- **MVP:** Simple keyword/rule-based matching
- **V2:** Semantic/AI-powered (vector embeddings + similarity search)
- **Flow:** Game state → Embed situation → Query vector DB → Retrieve top-K knowledge → Load into context

**5. Execution Model: Hybrid Session + Checkpoint**
- **Long-running session:** Maintains conversational context during active play
- **Checkpoint/resume:** Cost management during idle periods
- **Agent Loop:** Game state → Process → Claude decides → Send keypress → Log outcome → Repeat
- **Copilot Loop (V2):** Player plays → System watches → Claude available for queries

**Key Architectural Decisions:**

1. **Turn-Based Advantage:** CDDA's turn-based nature = AI has infinite decision time (no real-time pressure)
2. **Single Version Target:** Latest stable CDDA only for MVP (simplifies knowledge gathering)
3. **Per-Action Decisions:** MVP uses simple decision granularity (defer chunked planning to V2)
4. **Read-Only Game State:** No modification of CDDA files/state for MVP (reduces risk)
5. **Stateless Knowledge Base:** Knowledge doesn't change during gameplay for MVP (adaptive learning in V2)

**Integration Points:**

- **CDDA → CDDAi:** Terminal output (ASCII) + JSON files (game data + save files)
- **CDDAi → CDDA:** Keypresses sent via pexpect
- **CDDAi → Claude:** Game state + knowledge → API call → Decision
- **CDDAi → User:** Logs, debug output, demo video (MVP); Chat interface (V2+)

**Scalability Considerations:**

- Architecture designed to scale from 3-day survival demo → full game lifecycle
- Hybrid patterns support expanding complexity without redesign
- Framework adaptable to other roguelikes (NetHack, Dwarf Fortress)

---

## Constraints and Assumptions

### Constraints

**Resource Constraints:**

1. **Solo Developer:**
   - Single developer (Adrian) with limited time
   - No team for parallel workstreams
   - Design decisions favor simplicity and speed

2. **Timeline Pressure:**
   - **MVP Target:** 2-3 weeks to working demo
   - Aggressive timeline drives scope ruthlessness
   - MVP must prove concept quickly for portfolio value

3. **Budget Limitations:**
   - Minimal direct costs (Claude API usage ~$50-200)
   - No budget for third-party services or tools
   - Must use free/existing resources

4. **Platform Specificity:**
   - **macOS Only (MVP):** Development and testing on single platform
   - Cross-platform support deferred to V2
   - Limits immediate user base but reduces complexity

**Technical Constraints:**

5. **CDDA Version Lock:**
   - Target latest stable release only
   - No version compatibility layer for MVP
   - Knowledge base specific to one version
   - Reduces maintenance burden but limits longevity

6. **Terminal-Based Limitation:**
   - Must work with CDDA's terminal interface
   - ASCII parsing complexity
   - No direct game memory access
   - Screen capture limitations (ANSI escape sequences, formatting)

7. **AI Context Window:**
   - ~200K token limit requires careful context management
   - Can't load entire knowledge base simultaneously
   - Must prioritize relevant knowledge dynamically
   - Retrieval strategy critical for performance

8. **Game Complexity:**
   - CDDA has 414+ keybindings (massive action space)
   - Complex state representation (thousands of variables)
   - Emergent gameplay (hard to encode all strategies)
   - Knowledge gathering is time-intensive

**Business Constraints:**

9. **Opportunity Cost:**
   - [NEEDS CONFIRMATION] Time not spent on client work
   - Must justify investment via portfolio value
   - Risk of over-engineering for demo purposes

10. **No Existing User Base:**
    - Starting from zero users
    - Distribution/marketing challenge for V2+
    - Dependent on CDDA community for validation

---

### Key Assumptions

**User Assumptions:**

1. **Problem Validation:**
   - ASSUME: CDDA's learning curve genuinely deters casual players
   - ASSUME: AI assistance makes game more accessible (not just a gimmick)
   - RISK: Users may prefer the challenge, reject AI assistance as "cheating"

2. **Target User Behavior:**
   - ASSUME: "Interested but intimidated" gamers exist in sufficient numbers
   - ASSUME: They want to experience CDDA but lack patience for learning curve
   - RISK: Actual demand lower than assumed

3. **Portfolio Impact:**
   - ASSUME: Impressive technical demo converts to agency business
   - ASSUME: Clients value novel AI applications over standard implementations
   - NEEDS VALIDATION: Track lead generation and conversion after demo completion

**Technical Assumptions:**

4. **AI Capability:**
   - ASSUME: Claude can learn CDDA mechanics via knowledge base
   - ASSUME: AI can make contextually appropriate survival decisions
   - ASSUME: 200K context window sufficient for decision-making
   - RISK: AI hallucinates invalid actions, makes nonsensical decisions
   - VALIDATION: MVP will prove/disprove this assumption

5. **Terminal Automation Reliability:**
   - ASSUME: pexpect reliably captures screen and sends keypresses
   - ASSUME: ASCII parsing accurately extracts game state
   - ASSUME: System runs for hours without crashes
   - VALIDATION: Technical research suggests high confidence, MVP will confirm

6. **Knowledge Base Sufficiency:**
   - ASSUME: Game JSON + 2-3 survival guides = sufficient knowledge for 3-day survival
   - ASSUME: Simple keyword retrieval adequate for MVP
   - RISK: Knowledge gaps cause AI failures
   - MITIGATION: Iteratively expand knowledge base based on failure analysis

**Game Assumptions:**

7. **CDDA Stability:**
   - ASSUME: Latest stable CDDA release remains available
   - ASSUME: No breaking changes during MVP development (2-3 weeks)
   - ASSUME: Game mechanics don't change dramatically
   - RISK: Low (stable releases are stable)

8. **Turn-Based Advantage:**
   - ASSUME: Turn-based nature eliminates need for fast decision-making
   - ASSUME: 5-second decision latency acceptable
   - VALIDATION: User testing in V2 will confirm acceptable latency

**Business Assumptions:**

9. **Timeline Feasibility:**
   - ASSUME: 2-3 weeks sufficient for MVP implementation
   - ASSUME: Technical research (already complete) significantly de-risks timeline
   - RISK: Unexpected complexity in knowledge base curation or decision logic
   - MITIGATION: Ruthless scope control, MVP success criteria clearly defined

10. **Open Source Strategy (TBD):**
    - [NEEDS CONFIRMATION] ASSUME: Open sourcing generates more value than keeping proprietary
    - [NEEDS CONFIRMATION] ASSUME: Community contributions enhance rather than compete
    - DECISION DEFERRED: Make decision post-MVP validation

---

## Risks and Open Questions

### Key Risks

**High Impact / High Probability:**

1. **AI Decision Quality Risk**
   - **Risk:** AI makes nonsensical decisions, fails to survive 3 days reliably
   - **Impact:** MVP fails, portfolio value destroyed
   - **Probability:** Medium (untested assumption)
   - **Mitigation:** Start with simple survival scenario, iterative knowledge base expansion, extensive testing
   - **Contingency:** If AI fails consistently, pivot to Copilot-only (Q&A assistance, not autonomous play)

2. **Timeline Overrun Risk**
   - **Risk:** MVP takes 4-6 weeks instead of 2-3 weeks
   - **Impact:** Reduced ROI, opportunity cost increases
   - **Probability:** Medium (common in software projects)
   - **Mitigation:** Ruthless scope control, daily progress tracking, pre-completed technical research
   - **Contingency:** Accept reduced scope (e.g., survive 1 day instead of 3)

**High Impact / Medium Probability:**

3. **Knowledge Base Curation Complexity**
   - **Risk:** Curating sufficient CDDA knowledge takes longer than expected (1+ week vs 3-5 days)
   - **Impact:** Timeline delays, MVP quality suffers
   - **Probability:** Medium (CDDA is very complex)
   - **Mitigation:** Start with minimal knowledge, expand iteratively based on AI failure patterns
   - **Contingency:** Use AI to help extract/summarize knowledge from wiki and guides

4. **Terminal Automation Brittleness**
   - **Risk:** Screen capture fails on certain game states (complex ANSI, edge cases)
   - **Impact:** System crashes or makes blind decisions
   - **Probability:** Low-Medium (pexpect is mature, but CDDA is complex)
   - **Mitigation:** Extensive testing, fallback to JSON-only decisions if screen parse fails
   - **Contingency:** Develop CDDA mod for direct state export (V2 feature brought forward)

**Medium Impact / Medium Probability:**

5. **Portfolio Value Uncertainty**
   - **Risk:** Demo doesn't generate expected client interest or business value
   - **Impact:** ROI lower than expected, time investment not justified
   - **Probability:** Medium (hard to predict market reaction)
   - **Mitigation:** Pre-validate with network, create multiple content formats (video, blog, talk)
   - **Contingency:** Pivot to V2 for actual product revenue, or adapt framework to client engagements

6. **Community Reception Risk**
   - **Risk:** CDDA community reacts negatively ("AI ruins the game", "this is cheating")
   - **Impact:** Limited user adoption, negative word-of-mouth
   - **Probability:** Low-Medium (some hardcore players may object)
   - **Mitigation:** Frame as learning/accessibility tool, not competitive advantage; optional opt-in
   - **Contingency:** Focus on portfolio value, not community adoption

**Low Impact / Various Probability:**

7. **Scope Creep Risk**
   - **Risk:** Feature creep extends MVP timeline
   - **Impact:** Timeline delays
   - **Probability:** Medium (common temptation)
   - **Mitigation:** Written MVP success criteria, ruthless "not in scope" enforcement

8. **CDDA Version Changes**
   - **Risk:** CDDA updates during development with breaking changes
   - **Impact:** Knowledge base invalidation, rework required
   - **Probability:** Low (stable releases are stable over weeks/months)
   - **Mitigation:** Version lock to specific release, document version explicitly

---

### Open Questions

**Strategic Questions:**

1. **Open Source Strategy?**
   - Should CDDAi be open sourced after MVP validation?
   - What's the business model if open sourced? (Consulting, premium features, donations?)
   - When to make this decision? (Post-MVP, post-V2, never?)

2. **Product vs Portfolio?**
   - Is the long-term goal a product with users, or primarily a portfolio showcase?
   - If product: Freemium? Subscription? One-time purchase? Free + consulting upsell?
   - How much post-MVP investment justified if portfolio value achieved?

3. **Distribution Strategy (V2)?**
   - If not open source: How do users install/run CDDAi?
   - Packaging complexity (Python, dependencies, CDDA integration)?
   - Web-based (V3) eliminates this problem, but far future

**Technical Questions:**

4. **Knowledge Base Structure?**
   - How to organize knowledge for optimal retrieval without vector DB?
   - Folder structure? File formats? Indexing strategy?
   - Decision: Will prototype during MVP implementation

5. **ASCII Parsing Approach?**
   - Parse terminal screen buffer line-by-line or use regex patterns?
   - How to handle ANSI escape sequences reliably?
   - How to extract structured data (HP, hunger, position, inventory)?
   - Decision: Will experiment early in MVP development

6. **State Representation?**
   - What subset of game state to pass to Claude for decisions?
   - How to represent visually (ASCII screen) + structurally (JSON data)?
   - How much context history to include?
   - Decision: Will iterate based on AI decision quality

7. **Decision Logging Format?**
   - What information to log for each decision?
   - How to make logs useful for debugging and demo narration?
   - JSON? Markdown? Structured format?
   - Decision: Will define during implementation

**User Experience Questions (V2):**

8. **Copilot Mode Interface?**
   - Chat window? Terminal split-screen? Separate application?
   - How does player trigger AI assistance?
   - Real-time suggestions vs on-demand queries?
   - Decision: Deferred to V2

9. **Learning Progression?**
   - How to track player progress from AI-dependent → self-sufficient?
   - Should AI gradually reduce assistance as player learns?
   - Gamification of learning process?
   - Decision: Deferred to V2

**Business Questions:**

10. **Success Metrics Validation?**
    - How to measure portfolio impact? (Leads generated, conversion rate, deal attribution?)
    - How to track community reception? (Reddit upvotes, GitHub stars, Discord feedback?)
    - When to evaluate if continuing to V2 is justified?
    - Decision: Define tracking plan post-MVP launch

---

### Areas Needing Further Research

**Immediate (Pre-MVP or During MVP):**

1. **CDDA Knowledge Curation:**
   - Identify best survival guides (wiki pages, Reddit posts, YouTube transcripts)
   - Extract keybinding mappings from game files
   - Structure item/recipe data from game JSON
   - Timeline: Week 1 of MVP development

2. **ASCII Parsing Libraries:**
   - Research Python libraries for ANSI/terminal parsing (pyte, ansi2html, etc.)
   - Evaluate if custom parser needed or library sufficient
   - Timeline: Days 1-2 of MVP development

3. **CDDA Game State Files:**
   - Understand save file format and structure
   - Identify what state data is accessible vs hidden
   - Determine if real-time state reading possible or only pre/post-session
   - Timeline: Days 1-3 of MVP development

**Post-MVP (Before V2):**

4. **Vector Database Selection:**
   - Compare Chroma, Pinecone, Weaviate, Qdrant for knowledge retrieval
   - Evaluate embedding models (OpenAI, Anthropic, open source)
   - Prototype semantic search for CDDA knowledge
   - Timeline: Post-MVP, before V2 development

5. **Community Validation:**
   - Share demo with r/cataclysmdda and CDDA Discord
   - Gather feedback on utility, accuracy, interest
   - Identify potential contributors or collaborators
   - Timeline: Post-MVP completion

6. **Market Research (if Product Path):**
   - Survey roguelike community for willingness to pay
   - Estimate total addressable market size
   - Analyze competitive landscape (other AI gaming assistants)
   - Timeline: Only if pursuing product path post-MVP

**Long-term (V3+ Only):**

7. **Web Interface Technology Stack:**
   - Frontend framework selection (React, Vue, Svelte?)
   - Backend API design (FastAPI, Flask, Express?)
   - Real-time communication (WebSocket, Server-Sent Events?)
   - Timeline: Only if pursuing "Cursor meets CDDA" vision

8. **Multi-Game Framework Architecture:**
   - How to abstract CDDAi patterns for other roguelikes?
   - Common interfaces vs game-specific implementations?
   - Pluggable knowledge bases and parsers?
   - Timeline: Only if pursuing platform play

---

## Appendices

### A. Research Summary

This product brief was informed by two comprehensive research sessions:

**1. Brainstorming Session (2025-10-11)**
- **Facilitator:** Strategic Business Analyst Mary
- **Duration:** ~90 minutes
- **Techniques Used:** First Principles Thinking, SCAMPER Method, What If Scenarios, Morphological Analysis
- **Key Outputs:**
  - Hybrid architecture pattern identified as core design philosophy
  - MVP scope defined: Agent-only, 3-day survival demo, 2-3 week timeline
  - V2 vision: Copilot mode + enhanced intelligence features
  - V3 moonshot: "Cursor meets CDDA" conversational gameplay interface
  - 40+ architectural decisions and system configurations documented
- **Strategic Insights:**
  - "Knowledge Over Perception" - Core challenge is understanding game state meaning, not just capturing it
  - "Progressive Ambition" - Start focused but architect for expansion
  - "Showcase Over Product" - Primary value is portfolio demonstration for AI dev agency
- **Document:** `docs/brainstorming-session-results-2025-10-11.md`

**2. Technical Research: Terminal I/O (2025-10-12)**
- **Research Type:** Technical/Architecture Evaluation
- **Focus:** Terminal screen capture and input control methods for CDDA
- **Technologies Evaluated:** pexpect, PTY/ptyprocess, tmux+libtmux, pyte+PTY, subprocess
- **Recommendation:** **pexpect** - scored 19/20 on weighted analysis
- **Decision Factors:** Time to market, developer productivity, reliability, minimal dependencies
- **Key Findings:**
  - pexpect: Best documented, mature (21M weekly downloads), simple API
  - Alternative options viable but add complexity or external dependencies
  - ADR-001 documented for architecture decision traceability
  - Implementation roadmap: 14-day plan (POC → Core Loop → Demo → Polish)
- **Document:** `docs/technical-research-2025-10-12.md`

**Research Methodology:**
- First Principles Thinking identified fundamental truths (turn-based nature, structured data, 414+ keybindings)
- SCAMPER Method generated architectural innovations (hybrid patterns, chunked planning, "Cursor meets CDDA")
- Morphological Analysis systematically explored all parameter combinations
- Technical evaluation used weighted scoring matrix aligned to project constraints

**Gaps and Future Research Needs:**
- CDDA knowledge curation strategy (which guides, how to structure)
- ASCII parsing approach (libraries vs custom)
- State representation optimization
- Vector database selection (V2)
- Community validation methodology

---

### B. Stakeholder Input

**Primary Stakeholder: Adrian (Solo Developer & AI Agency Owner)**

**Key Inputs:**
- **Primary Problem:** Accessibility gap - hardcore roguelikes inaccessible to casual players
- **Strategic Value:** Portfolio showcase for AI dev agency capabilities
- **Timeline Constraint:** 2-3 weeks for MVP (aggressive but achievable)
- **Platform:** macOS development environment
- **Risk Tolerance:** Willing to experiment with novel AI application
- **Success Definition:** Working demo that generates client interest and showcases technical capabilities

**Decisions Made:**
- Agent-only mode for MVP (defer Copilot to V2)
- Latest stable CDDA only (no version compatibility)
- Simple knowledge base (defer vector DB to V2)
- Per-action decisions (defer chunked planning to V2)
- Focus on 3-day survival scenario (minimal viable proof of concept)

**Open Questions Deferred:**
- Open source strategy (decide post-MVP)
- Product vs portfolio long-term direction (evaluate after MVP validation)
- Distribution approach (V2 concern only)

**No External Stakeholders (MVP Phase):**
- CDDA community: Will engage post-MVP for validation
- Potential clients: Will showcase demo after completion
- End users: Not involved until V2 (if product path pursued)

---

### C. References

**CDDA Resources:**
- Official Website: https://cataclysmdda.org/
- GitHub Repository: https://github.com/CleverRaven/Cataclysm-DDA
- Official Wiki: https://cddawiki.chezzo.com/cdda_wiki/index.php
- Community Subreddit: https://www.reddit.com/r/cataclysmdda/
- Community Discord: https://discord.gg/cataclysm-dda

**Technical Documentation:**
- pexpect Documentation: https://pexpect.readthedocs.io/
- Python PTY Module: https://docs.python.org/3/library/pty.html
- Claude API Documentation: https://docs.anthropic.com/
- Claude Code CLI: https://claude.com/claude-code

**Research Frameworks:**
- First Principles Thinking: https://fs.blog/first-principles/
- SCAMPER Method: https://www.mindtools.com/pages/article/newCT_02.htm
- Morphological Analysis: https://en.wikipedia.org/wiki/Morphological_analysis_(problem-solving)

**AI Gaming Applications:**
- OpenAI Five (Dota 2): https://openai.com/research/openai-five
- DeepMind AlphaStar (StarCraft II): https://deepmind.com/blog/article/alphastar-mastering-real-time-strategy-game-starcraft-ii
- AI Dungeon: https://play.aidungeon.io/

**Roguelike AI Research:**
- NetHack Challenge: https://nethackchallenge.com/
- MiniHack Environment: https://github.com/facebookresearch/minihack
- Procedural Content Generation: https://procedural-content-generation-wiki.github.io/

**Related Projects:**
- [NEEDS RESEARCH] Other AI assistants for complex games
- [NEEDS RESEARCH] Accessibility tools for hardcore games
- [NEEDS RESEARCH] Conversational game interfaces

**Project Documents:**
- Brainstorming Session Results: `docs/brainstorming-session-results-2025-10-11.md`
- Technical Research Report: `docs/technical-research-2025-10-12.md`
- This Product Brief: `docs/product-brief-CDDAi-2025-10-12.md`
- Project Repository: `/Users/rek/MAIN/1. Projects/CDDAi/`

---

_This Product Brief serves as the foundational input for Product Requirements Document (PRD) creation._

_Next Steps: Handoff to Product Manager for PRD development using the BMM PRD workflow, or proceed directly to MVP implementation planning._

**Document Status:** Draft Complete - Ready for Review

**[PM-TODO] Items Requiring Product Manager Attention:**
1. Validate all [NEEDS CONFIRMATION] assumptions
2. Define specific user adoption metrics for V2 (if product path)
3. Establish portfolio value tracking methodology
4. Make open source strategy decision post-MVP
5. Evaluate product vs portfolio direction after MVP validation
