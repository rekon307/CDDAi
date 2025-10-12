# Project Workflow Analysis

**Date:** 2025-10-12
**Project:** CDDAi
**Analyst:** Adrian

## Assessment Results

### Project Classification

- **Project Type:** Desktop application (Python terminal automation)
- **Project Level:** Level 2 (Small complete system)
- **Instruction Set:** instructions-med.md (Focused PRD for Levels 1-2)

### Scope Summary

- **Brief Description:** AI-powered assistant system that makes Cataclysm: Dark Days Ahead (CDDA) accessible through intelligent AI guidance. MVP focuses on Agent Mode (autonomous play) with 3-day survival demo as portfolio showcase. Hybrid architecture combining ASCII screen capture + JSON parsing, with pexpect-based terminal control.

- **Estimated Stories:** 8-12 stories
  - Terminal I/O infrastructure (3-4 stories)
  - Knowledge system setup (2-3 stories)
  - Agent decision loop (2-3 stories)
  - Demo and polish (1-2 stories)

- **Estimated Epics:** 2 epics
  - Epic 1: Core Infrastructure (Terminal I/O + Knowledge Base)
  - Epic 2: Agent Intelligence & Demo

- **Timeline:** 2-3 weeks for MVP (aggressive timeline for solo developer)

### Context

- **Greenfield/Brownfield:** Greenfield (new project)
- **Existing Documentation:**
  - ✅ Product Brief (comprehensive, 1,090 lines)
  - ✅ Technical Research Report (ADR-001: pexpect selected for terminal I/O)
  - ✅ Brainstorming Session Results (architectural decisions, hybrid patterns)
- **Team Size:** Solo developer (Adrian)
- **Deployment Intent:** Local macOS development, portfolio showcase demo video

## Recommended Workflow Path

### Primary Outputs

**For Level 2 Project:**
1. **PRD (Product Requirements Document)** - Focused version for small system
   - Problem statement and solution overview
   - MVP scope and success criteria
   - User stories (8-12 estimated)
   - Technical requirements summary
   - Out of scope (V2+ features)

2. **Tech Spec (Technical Specification)** - Implementation guide
   - System architecture (hybrid ASCII+JSON, pexpect control)
   - Component design (screen capture, parser, decision loop, knowledge base)
   - Data models and interfaces
   - Implementation roadmap (2-3 weeks)
   - Risk mitigation strategies

3. **Epic Stories** (Optional for Level 2) - If needed for sprint planning
   - Epic 1: Core Infrastructure breakdown
   - Epic 2: Agent Intelligence breakdown

### Workflow Sequence

**Step-by-step execution plan:**

1. ✅ **Router Assessment** (Completed)
   - Analyzed existing documentation
   - Confirmed Level 2 classification
   - Generated this workflow analysis

2. **Generate PRD** (Next - using instructions-med.md)
   - Focus on MVP scope (Agent Mode, 3-day survival)
   - Reference existing Product Brief extensively
   - Define 8-12 user stories across 2 epics
   - Clear success criteria and acceptance tests
   - Document what's explicitly out of scope (Copilot mode, V2+ features)

3. **Generate Tech Spec** (After PRD)
   - Technical implementation details
   - Architecture diagrams and component design
   - pexpect integration patterns (from ADR-001)
   - Knowledge base structure
   - Agent decision loop design
   - Testing strategy
   - 2-3 week implementation roadmap

4. **Route to Solutioning Workflow** (Level 2 standard)
   - Pass PRD + Tech Spec to 3-solutioning workflow
   - Architecture review and refinement
   - Technical feasibility validation

### Next Actions

**Immediate (Today):**
1. Invoke PRD workflow with Level 2 context
2. Generate focused PRD using instructions-med.md
3. Review and approve PRD sections

**This Week:**
1. Generate Tech Spec after PRD approval
2. Route to 3-solutioning workflow for architecture review
3. Begin MVP implementation

**Week 2-3:**
1. Execute development based on Tech Spec roadmap
2. Iterative testing and debugging
3. Record demo video for portfolio

## Special Considerations

### Technical Constraints
- **Platform:** macOS only for MVP (Darwin 25.0.0)
- **Timeline Pressure:** 2-3 weeks is aggressive - ruthless scope control required
- **Solo Developer:** No team for parallel work - sequential execution necessary
- **External Dependency:** CDDA latest stable release (version lock)

### Strategic Context
- **Primary Goal:** Portfolio showcase for AI dev agency (not commercial product)
- **Success Metric:** Compelling demo video showing autonomous 3-day survival
- **Future Vision:** "Cursor meets CDDA" conversational interface (V3+)

### Documentation Richness
- Existing Product Brief is exceptionally comprehensive (1,090 lines)
- Technical research complete with ADR (pexpect selected)
- Architectural patterns defined (hybrid everything)
- MVP scope clearly defined with V2+ roadmap
- **Advantage:** Can generate PRD quickly by structuring existing research

### Risk Factors
1. **AI Decision Quality** - Untested assumption that Claude can learn CDDA mechanics
2. **Timeline Overrun** - Common risk with aggressive schedule
3. **Knowledge Base Complexity** - CDDA is very complex (414+ keybindings)
4. **Terminal Automation Brittleness** - Screen capture edge cases

## Technical Preferences Captured

### From Technical Research (ADR-001):

**Core Technology Stack:**
- **Terminal I/O:** pexpect (Python automation library)
  - Rationale: 19/20 weighted score, excellent docs, proven reliability
  - Alternatives documented: tmux+libtmux (visual debugging), PTY/ptyprocess (max control)
- **Programming Language:** Python 3.x
- **AI/LLM:** Claude via Claude Code CLI (~200K context window)
- **Knowledge Storage (MVP):** File-based (JSON + markdown guides)
  - V2: Vector database (Chroma, Pinecone, Weaviate)

**Architecture Patterns:**
- **Hybrid Data Capture:** ASCII screen + JSON game state (redundancy and validation)
- **Hybrid Knowledge:** Static base layer + adaptive learning layer (V2)
- **Hybrid Storage:** Context window + external storage (optimize for context limits)
- **Execution Model:** Long-running session with checkpoint/resume capability

**Development Tools:**
- Version Control: Git (repository initialized)
- Documentation: Markdown in docs/ folder
- Project Management: BMM workflows

### Key Architectural Decisions:
1. Turn-based advantage (infinite decision time for AI)
2. Single version target (latest stable CDDA only)
3. Per-action decisions for MVP (defer chunked planning to V2)
4. Read-only game state (no CDDA file modification)
5. Agent-only mode (defer Copilot to V2)

### MVP Scope Constraints:
**Included:**
- Terminal I/O via pexpect
- Basic knowledge base (JSON + 2-3 survival guides)
- Agent Mode autonomous play
- 3-day survival demo scenario
- Logging and observability

**Explicitly Excluded (V2+):**
- Copilot Mode (interactive assistance)
- Vector database (semantic search)
- Chunked planning (task-level reasoning)
- Save-aware memory
- Extended scenarios (beyond 3 days)
- Web interface ("Cursor meets CDDA" vision)

---

_This analysis serves as the routing decision for the adaptive PRD workflow and will be referenced by future orchestration workflows._
