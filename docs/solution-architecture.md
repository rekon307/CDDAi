# CDDAi Solution Architecture Document

**Project:** CDDAi
**Date:** 2025-10-12
**Author:** Adrian

## Executive Summary

CDDAi is an AI-powered autonomous gameplay agent for Cataclysm: Dark Days Ahead (CDDA), a complex roguelike survival game. The system combines hybrid data capture (ASCII terminal screen + JSON game state parsing), file-based knowledge storage, and Claude AI decision-making to enable autonomous 3-day survival gameplay for portfolio demonstration purposes.

**Key Architectural Decisions:**
- **Monolithic layered architecture** - Single Python application organized into 5 distinct layers for clear separation of concerns
- **Hybrid data capture** - Combines ASCII screen parsing and JSON file reading for redundant, validated game state understanding
- **pexpect-based terminal automation** - Reliable process control and keyboard input injection
- **File-based knowledge system** - JSON databases + markdown guides for game mechanics, items, recipes, and survival strategies
- **Click-based CLI** - Professional command-line interface with subcommand structure extensible to future modes

**Target Outcome:** Autonomous agent achieving 80%+ survival rate over 3 in-game days, generating decision logs suitable for demo video narration.

**Timeline:** 2-3 weeks MVP implementation by solo developer on macOS platform.

## 1. Technology Stack and Decisions

### 1.1 Technology and Library Decision Table

| Category | Technology | Version | Rationale |
|----------|------------|---------|-----------|
| **Core Runtime** | Python | 3.11+ | Excellent library ecosystem, rapid development, strong async support for future features |
| **Terminal Automation** | pexpect | 4.9.0 | Industry-standard terminal control, 21M+ weekly downloads, excellent documentation, simple API for beginners |
| **CLI Framework** | click | 8.1.7 | De facto standard for Python CLIs, decorator-based syntax, automatic help generation, 75M+ weekly downloads |
| **AI/LLM Integration** | Claude Code CLI | latest | ~200K token context window, excellent reasoning capabilities, already available in development environment |
| **Configuration Management** | PyYAML | 6.0.1 | Human-readable config format, standard library for Python configuration files |
| **Logging Framework** | Python logging | stdlib | Built-in, zero dependencies, adequate for structured decision logging needs |
| **JSON Parsing** | json | stdlib | Built-in, fast, handles CDDA JSON data structures efficiently |
| **File System Operations** | pathlib | stdlib | Modern Python path handling, type-safe, cross-platform (though MVP is macOS-only) |
| **Testing Framework** | pytest | 7.4.3 | Industry standard, powerful fixtures, excellent plugin ecosystem, beginner-friendly |
| **Code Quality** | black | 23.12.1 | Opinionated formatter, eliminates style debates, standard in Python community |
| **Type Checking** | mypy | 1.7.1 | Static type checking, catches bugs early, improves code documentation |
| **Dependency Management** | pip + venv | stdlib | Simple, no additional tooling needed, adequate for small project scope |
| **Version Control** | git | 2.39+ | Industry standard, GitHub integration for portfolio showcase |

**Design Philosophy:** Prefer standard library and well-established packages with extensive documentation (critical for beginner developer) over cutting-edge alternatives. Minimize external dependencies to reduce setup complexity and potential version conflicts.

## 2. Architecture Overview

### 2.1 Architecture Style: Monolithic Layered Architecture

CDDAi uses a **layered architecture pattern** where each layer has specific responsibilities and communicates only with adjacent layers. Think of it like a building where each floor provides services to the floor above it.

**Why Monolith?**
- **Simplicity**: All code in one process, easier to debug and develop
- **Performance**: No network overhead (function calls instead of HTTP requests)
- **Timeline**: Solo developer with 2-3 week deadline needs fastest development path
- **Scale**: Portfolio demo doesn't require distributed system complexity

**Why Layers?**
- **Separation of concerns**: Each layer handles one aspect (perception, knowledge, decision-making, execution)
- **Testability**: Layers can be tested independently with mocks
- **Maintainability**: Changes to one layer don't cascade to all layers
- **Clear dependencies**: Lower layers never depend on higher layers (clean architecture principle)

### 2.2 Layer Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 5: CLI Interface                                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ CLICommands (click-based)                              │ │
│  │ - agent command                                        │ │
│  │ - configuration validation                             │ │
│  │ - entry point                                          │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 4: Decision Layer (Brain)                            │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ DecisionEngine - Orchestrates decision loop            │ │
│  │ AIInterface - Communicates with Claude Code CLI       │ │
│  │ GoalManager - Tracks high-level objectives            │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 3: Knowledge Layer (Memory)                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ KnowledgeBase - Storage and retrieval                 │ │
│  │ ContextAnalyzer - Situation assessment                │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 2: Perception Layer (Senses)                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ ScreenCapture - Reads ASCII terminal buffer           │ │
│  │ ScreenParser - Extracts game state from ASCII         │ │
│  │ JSONReader - Parses CDDA data files                   │ │
│  │ StateComposer - Merges ASCII + JSON → unified state   │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 1: Execution Layer (Hands)                           │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ SessionManager - Coordinates game session lifecycle   │ │
│  │ MenuNavigator - Automates CDDA startup navigation     │ │
│  │ TerminalController - Spawns/controls CDDA via pexpect │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
                    ┌───────────────┐
                    │  CDDA Game    │
                    │  (Terminal)   │
                    └───────────────┘

Cross-Cutting: DecisionLogger (all layers use it)
```

### 2.3 Data Flow: How One Game Turn Works

This section walks through exactly what happens when CDDAi makes one decision. Understanding this flow is key to understanding the entire system.

**Step 1: Capture Current State** (Perception Layer)
1. `ScreenCapture.capture_screen()` reads the terminal buffer using pexpect
   - Returns raw ASCII text with ANSI color codes
   - Example: "\033[32mHealth: 100\033[0m  Thirst: Quenched"

2. `ScreenParser.parse_state(ascii_text)` extracts structured data
   - Parses health, thirst, hunger, location, nearby items, threats
   - Returns: `{"health": 100, "thirst": "quenched", "location": "shelter"}`

3. `JSONReader.read_game_state()` reads CDDA save file
   - Parses character stats, inventory, world state from JSON
   - Returns: `{"inventory": [...], "skills": {...}, "world_time": 480}`

4. `StateComposer.compose_state(ascii_data, json_data)` merges both sources
   - Creates unified game state representation
   - Validates consistency (ASCII health should match JSON health)
   - Returns: Complete `GameState` object

**Step 2: Retrieve Relevant Knowledge** (Knowledge Layer)
5. `ContextAnalyzer.analyze_situation(game_state)` determines context
   - Identifies: "Player is thirsty, near water source, low threat"
   - Returns: `["thirst_mechanics", "water_sources", "basic_survival"]`

6. `KnowledgeBase.get_knowledge(context_tags)` loads relevant info
   - Reads knowledge files for thirst mechanics, water finding
   - Returns: "Thirst increases every 30 minutes. Drink water at wells, toilets, bottles."

**Step 3: Make Decision** (Decision Layer)
7. `DecisionEngine.decide_action()` orchestrates the decision process
   - Receives: game_state + relevant_knowledge
   - Calls: AIInterface to query Claude

8. `AIInterface.query_claude(state, knowledge, goal)` builds prompt and queries AI
   - Constructs prompt: "Current state: [state]. Knowledge: [knowledge]. Goal: Survive. What action?"
   - Calls Claude Code CLI via subprocess
   - Receives: `{"action": "e", "reasoning": "Examine nearby to find water container"}`

**Step 4: Execute Action** (Execution Layer)
9. `DecisionEngine.execute_action(action)` sends keypress to game
   - Calls: `TerminalController.send_keypress("e")`
   - pexpect writes "e" to CDDA's stdin

10. `TerminalController.send_keypress("e")` injects keypress
    - Uses pexpect.send() to write to terminal
    - Waits for game to process input

**Step 5: Log Decision** (Cross-Cutting)
11. `DecisionLogger.log_decision()` records entire flow
    - Logs: state snapshot, reasoning, action, timestamp
    - Writes to: `logs/decisions.jsonl` for demo narration

**Step 6: Loop**
12. Return to Step 1 for next game turn

**Total Time per Turn:** <5 seconds (NFR002 requirement)
- Capture: <500ms
- Knowledge retrieval: <1s
- AI decision: <3s (Claude API call)
- Execution: <100ms

### 2.4 Key Architectural Patterns

**Pattern 1: Hybrid Data Capture (Redundancy + Validation)**
- **What**: Capture game state from both ASCII screen AND JSON files
- **Why**: ASCII shows what player sees, JSON provides ground truth - combining both gives confidence
- **Example**: ASCII shows "Health: ???" when poisoned, JSON reveals exact HP value
- **Implementation**: StateComposer validates both sources match, logs discrepancies

**Pattern 2: Context-Aware Knowledge Loading**
- **What**: Only load relevant knowledge subset based on current situation
- **Why**: Claude has 200K token limit - can't load entire CDDA wiki every turn
- **Example**: Near crafting menu → load crafting recipes. In combat → load combat tactics.
- **Implementation**: ContextAnalyzer uses rule-based tagging to select knowledge files

**Pattern 3: Layered Testing Strategy**
- **What**: Each layer has isolated unit tests + integration tests across layers
- **Why**: Catch bugs early at lowest level, validate layer interactions separately
- **Example**: ScreenParser tested with fixture ASCII strings, DecisionEngine tested with mock AIInterface
- **Implementation**: pytest fixtures for each layer, integration tests use real pexpect but mock CDDA

## 3. Data Architecture

### 3.1 Game State Representation

The `GameState` object is the single source of truth about the current game situation. It's passed between layers and logged for every decision.

**GameState Structure (Python dataclass):**

```python
@dataclass
class GameState:
    """Complete snapshot of CDDA game state at a single point in time."""

    # Core vitals (from ASCII + JSON)
    health: int              # 0-100, lower is worse
    thirst: str              # "Quenched" | "Thirsty" | "Very Thirsty" | "Dehydrated"
    hunger: str              # "Full" | "Hungry" | "Very Hungry" | "Starving"
    fatigue: str             # "Fresh" | "Tired" | "Exhausted"
    morale: int              # Affects performance

    # Location and environment (from ASCII)
    location: str            # "Shelter" | "Forest" | "Town"
    visible_items: List[str] # Items visible on screen
    visible_threats: List[str] # Monsters/zombies nearby

    # Character state (from JSON)
    inventory: List[Item]    # All carried items
    skills: Dict[str, int]   # Skill name → level
    world_time: int          # Minutes since game start

    # Metadata
    turn_number: int         # Increments each decision
    timestamp: datetime      # Real-world time

    # Validation
    consistency_score: float # 0.0-1.0, how well ASCII matches JSON
```

**Why This Structure?**
- **Beginner-Friendly**: Clear field names, documented types, easy to understand
- **Testable**: Can construct GameState in tests without running CDDA
- **Loggable**: Dataclass serializes to JSON for decision logs
- **Validated**: consistency_score alerts when ASCII/JSON disagree

### 3.2 Knowledge Base Structure

The knowledge base is organized as files on disk (no database for MVP). This keeps setup simple and makes knowledge human-readable.

**Directory Structure:**

```
data/knowledge_base/
├── mechanics/
│   ├── hunger_system.json       # How hunger works
│   ├── thirst_system.json       # Thirst mechanics
│   ├── health_damage.json       # Injury system
│   ├── temperature.json         # Heat/cold effects
│   └── morale.json              # Morale mechanics
├── items/
│   ├── food_items.json          # All food with nutrition
│   ├── water_sources.json       # Drinkable liquids
│   ├── weapons.json             # Weapon stats
│   └── tools.json               # Crafting tools
├── recipes/
│   ├── early_game_crafting.json # Beginner recipes
│   └── food_recipes.json        # Cooking recipes
├── keybindings/
│   └── cdda_controls.json       # All 414 keybindings
└── guides/
    ├── early_survival_guide.md  # First 3 days strategy
    ├── combat_tactics.md        # Fighting basics
    └── crafting_priorities.md   # What to craft first
```

**Knowledge File Format (JSON):**

```json
{
  "topic": "thirst_system",
  "tags": ["mechanics", "survival", "thirst"],
  "summary": "Thirst increases every 30 minutes. Drink water to reduce.",
  "details": {
    "thirst_levels": [
      {"level": "Quenched", "effect": "None", "duration_minutes": 180},
      {"level": "Thirsty", "effect": "-10% speed", "duration_minutes": 60},
      {"level": "Very Thirsty", "effect": "-30% speed, -1 health/hour", "duration_minutes": 30},
      {"level": "Dehydrated", "effect": "-50% speed, -5 health/hour", "duration_minutes": "until_death"}
    ],
    "water_sources": ["clean water", "water from toilet", "river water (needs boiling)"],
    "actions": [
      {"key": "e", "action": "Examine for water containers"},
      {"key": "E", "action": "Drink from water source"}
    ]
  }
}
```

**Why File-Based?**
- **Simplicity**: No database setup, no migrations, just edit JSON
- **Version Control**: Knowledge files tracked in git, changes are visible
- **Human-Readable**: Can manually update/correct knowledge easily
- **Fast Enough**: File I/O <1ms, meets NFR002 (<1s knowledge retrieval)

**Future V2 Upgrade Path:** Replace with vector database (Chroma/Pinecone) for semantic search when knowledge base exceeds ~100 files.

### 3.3 Decision Logs Format

Decision logs are append-only JSONL (JSON Lines) files - one JSON object per line. This makes them easy to parse and analyze later for demo narration.

**Log Entry Structure:**

```json
{
  "turn": 45,
  "timestamp": "2025-10-12T14:32:10.123Z",
  "game_time_minutes": 90,
  "state_snapshot": {
    "health": 95,
    "thirst": "Thirsty",
    "hunger": "Full",
    "location": "Shelter"
  },
  "context_tags": ["thirst_mechanics", "water_sources"],
  "ai_reasoning": "Player is thirsty. Last water 90 minutes ago. Should find water soon before Very Thirsty penalty. Nearby items include water bottle.",
  "action_taken": "e",
  "action_description": "Examine nearby items to find water bottle",
  "execution_time_ms": 3421
}
```

**Log File Location:** `logs/session_YYYYMMDD_HHMMSS.jsonl`

**Why JSONL?**
- **Streaming**: Can append without loading entire file
- **Crash-Safe**: Partial writes still produce valid log entries
- **Analysis-Ready**: Easy to parse for demo video narration script
- **Debuggable**: Human-readable, can grep for specific turns

## 4. Component and Integration Overview

This section describes each component in detail - what it does, why it exists, and how it interacts with other components.

### 4.1 Layer 1: Execution Layer

**Component: TerminalController**

**Purpose:** Manage the CDDA game process lifecycle and send keyboard input.

**Why It Exists:** We need a single component responsible for all terminal I/O to prevent conflicting pexpect calls and ensure clean process management.

**Responsibilities:**
- Spawn CDDA process using pexpect
- Send keypresses to game (simulate keyboard input)
- Detect game crashes/hangs
- Clean shutdown and restart

**Key Methods:**

```python
class TerminalController:
    """Controls CDDA game process via pexpect."""

    def __init__(self, cdda_path: str):
        """Initialize with path to CDDA executable."""
        self.cdda_path = cdda_path
        self.process = None

    def spawn_game(self) -> None:
        """Launch CDDA in terminal using pexpect.spawn()."""
        # pexpect.spawn() creates controlled terminal session
        # Returns immediately, game runs in background

    def send_keypress(self, key: str) -> None:
        """Send single keypress to CDDA (e.g., 'e' for examine)."""
        # Uses self.process.send(key) to inject input
        # Waits briefly for game to process

    def is_alive(self) -> bool:
        """Check if CDDA process is still running."""
        # Uses self.process.isalive()

    def restart(self) -> None:
        """Kill current process and spawn new one."""
        # Handles crash recovery

    def close(self) -> None:
        """Gracefully shut down CDDA."""
        # Send quit commands, wait for clean exit
```

**Dependencies:**
- **pexpect 4.9.0** - Terminal automation library
- **pathlib** - Path validation for cdda_path

**Error Handling:**
- Game crashes → Log error, call restart(), resume from last known state
- Invalid keypresses → Detect no state change, retry with corrected action
- Spawn failures → Raise exception with helpful message (check cdda_path)

**Testing Strategy:**
- Unit tests: Mock pexpect.spawn, verify method calls
- Integration tests: Spawn actual CDDA, send keys, verify process lifecycle

---

**Component: MenuNavigator**

**Purpose:** Automate CDDA startup menu navigation to reach gameplay state.

**Why It Exists:** CDDA requires navigating through multiple menus (main menu → new game/load game → world selection → character creation/selection) before reaching gameplay. Manual navigation is time-consuming and error-prone for automated testing. MenuNavigator handles this automatically.

**Responsibilities:**
- Detect current menu screen state (main menu, world selection, character creation, gameplay)
- Send appropriate keypresses to navigate menus
- Provide quick-start method for rapid test execution
- Handle menu navigation retries and timeouts

**Key Methods:**

```python
class MenuNavigator:
    """Automates CDDA startup menu navigation."""

    def __init__(self, terminal_controller: TerminalController):
        """Initialize with TerminalController for screen reading and keypress sending."""
        self.terminal = terminal_controller

    def navigate_to_gameplay(self) -> bool:
        """Full navigation sequence from launch to gameplay.

        Returns:
            True if gameplay reached, False if navigation failed
        """
        # Attempts quick_start() first, falls back to manual navigation
        # Retries up to 20 attempts with screen state detection

    def quick_start(self) -> bool:
        """Fast path using existing world/character.

        Assumes world and character already exist from previous run.
        Sequence: main menu → (Tab to Continue) → Confirm
        """
        # 30% faster than full navigation when world exists

    def is_gameplay(self, screen: str) -> bool:
        """Detect if current screen is gameplay (not a menu)."""
        # Checks for gameplay indicators: player '@' symbol, status bars
```

**Dependencies:**
- **TerminalController** (Layer 1) - For screen reading and keypress sending
- **ScreenCapture** (Layer 2) - For menu state detection

**Integration:**
- Called by SessionManager after TerminalController spawns CDDA
- Executes before DecisionEngine starts game loop
- Navigation duration: ~40 seconds for full sequence, ~10 seconds for quick start

**Edge Cases:**
- World doesn't exist → Full navigation creates new world
- Character doesn't exist → Creates random character
- Menu navigation fails → Retries with different key sequences
- Stuck in menu → Timeout after 20 attempts, returns False

**Testing Strategy:**
- Unit tests: Mock screen states, verify navigation logic
- Integration tests: Real CDDA spawn, verify successful navigation to gameplay

**Implementation:** `src/cddai/execution/menu_navigator.py` (added in Story 2.6)

---

### 4.2 Layer 2: Perception Layer

**Component: ScreenCapture**

**Purpose:** Read current ASCII terminal output from CDDA.

**Why It Exists:** Terminal screen content changes every turn. We need to capture the latest display before parsing.

**Responsibilities:**
- Read terminal buffer via pexpect
- Handle ANSI escape sequences (color codes)
- Detect screen updates (wait for stable output)

**Key Methods:**

```python
class ScreenCapture:
    """Captures ASCII screen output from CDDA terminal."""

    def __init__(self, terminal_controller: TerminalController):
        self.terminal = terminal_controller

    def capture_screen(self) -> str:
        """
        Capture current terminal screen as raw ASCII text.

        Returns:
            Raw terminal output including ANSI codes
            Example: "\033[32mHealth: 100\033[0m  Thirst: Quenched"
        """
        # Uses terminal.process.before to get output
        # Waits for output to stabilize (no new text for 100ms)

    def strip_ansi_codes(self, text: str) -> str:
        """Remove ANSI color codes for parsing."""
        # Regex: \033\[[0-9;]*m
        # Returns clean ASCII text
```

**Dependencies:**
- TerminalController (Layer 1)
- re (stdlib) - Regex for ANSI stripping

**Edge Cases:**
- **Partial renders**: Wait for stable output (no new text for 100ms)
- **Unicode characters**: CDDA uses ASCII + box-drawing chars, handle extended ASCII
- **Screen size changes**: Re-detect terminal dimensions

---

**Component: ScreenParser**

**Purpose:** Extract structured game state from ASCII terminal screen.

**Why It Exists:** ASCII screen is human-readable but not machine-readable. We need to parse specific patterns to extract health, thirst, location, etc.

**Responsibilities:**
- Parse player vitals (health, thirst, hunger, fatigue)
- Extract location and nearby items
- Detect threats (zombies, monsters)
- Handle edge cases (unknown values, obscured text)

**Key Methods:**

```python
class ScreenParser:
    """Parses game state from ASCII terminal output."""

    def parse_state(self, screen_text: str) -> Dict[str, Any]:
        """
        Extract structured game state from ASCII screen.

        Args:
            screen_text: Raw ASCII from ScreenCapture

        Returns:
            Dictionary with parsed fields:
            {
                "health": 95,
                "thirst": "Thirsty",
                "location": "Shelter",
                "visible_items": ["water bottle", "can of soup"],
                "visible_threats": []
            }
        """

    def _parse_vitals(self, text: str) -> Dict[str, Any]:
        """Parse health/thirst/hunger from status bar."""
        # Regex patterns for each stat
        # Example: r"Health:\s*(\d+)" matches "Health: 95"

    def _parse_location(self, text: str) -> str:
        """Extract current location from screen."""
        # Look for location indicators in UI

    def _parse_visible_items(self, text: str) -> List[str]:
        """Find items mentioned on screen."""
        # Pattern matching for item names
```

**Dependencies:**
- ScreenCapture (Layer 2)
- re (stdlib) - Regex patterns for parsing

**Challenges:**
- **Ambiguous text**: "Health: ???" when status unknown → Return None
- **Dynamic layouts**: CDDA screen changes with different menus → Detect context
- **False positives**: Item name in message vs actual nearby item → Validate location

**Testing Strategy:**
- Fixture-based: Create sample ASCII screens, test parsing accuracy
- Golden files: Save known-good screen captures, regression test parsing

---

**Component: JSONReader**

**Purpose:** Read and parse CDDA's JSON data files (save files, item definitions, recipes).

**Why It Exists:** JSON provides ground truth for game state that complements (and validates) ASCII parsing.

**Responsibilities:**
- Read character save file (player stats, inventory, skills)
- Read item definitions (stats, recipes, effects)
- Read game data files (monsters, mechanics)
- Cache frequently accessed data

**Key Methods:**

```python
class JSONReader:
    """Reads CDDA JSON data files."""

    def __init__(self, cdda_data_path: Path):
        self.data_path = cdda_data_path
        self.cache = {}  # Simple dict cache for frequently read files

    def read_save_file(self) -> Dict[str, Any]:
        """
        Read current character save file.

        Returns:
            {
                "health": 100,
                "thirst": 340,  # Higher = more thirsty
                "hunger": 0,    # 0 = full
                "inventory": [...],
                "skills": {...},
                "world_time": 480  # Minutes
            }
        """
        # Parse: cdda_data/save/charactername.sav

    def get_item_definition(self, item_id: str) -> Dict[str, Any]:
        """Look up item stats from game data files."""
        # Parse: cdda_data/data/json/items/*.json
        # Cache results for performance

    def get_recipe(self, recipe_id: str) -> Dict[str, Any]:
        """Get crafting recipe details."""
        # Parse: cdda_data/data/json/recipes/*.json
```

**Dependencies:**
- json (stdlib)
- pathlib (stdlib)

**Caching Strategy:**
- Item definitions: Cache on first read (rarely change)
- Save file: Re-read every turn (changes frequently)
- Game data: Cache entire files (never change during session)

**Error Handling:**
- File not found → Return empty dict, log warning
- Invalid JSON → Raise exception with filename (data corruption)

---

**Component: StateComposer**

**Purpose:** Merge ASCII-parsed data and JSON data into single unified GameState object.

**Why It Exists:** We have two sources of truth (ASCII + JSON). StateComposer creates the authoritative state and validates consistency.

**Responsibilities:**
- Combine ASCII and JSON into GameState dataclass
- Validate consistency (ASCII health should match JSON health)
- Resolve conflicts (prefer JSON when ASCII is ambiguous)
- Calculate consistency score for logging

**Key Methods:**

```python
class StateComposer:
    """Merges ASCII + JSON into unified GameState."""

    def compose_state(
        self,
        ascii_data: Dict[str, Any],
        json_data: Dict[str, Any],
        turn_number: int
    ) -> GameState:
        """
        Create unified GameState from both data sources.

        Validation logic:
        - If ASCII and JSON both have health, values should match ±5
        - If ASCII is ambiguous ("???"), use JSON value
        - Calculate consistency_score = matched_fields / total_fields

        Returns:
            GameState object with merged data
        """

    def _validate_consistency(
        self,
        ascii_val: Any,
        json_val: Any,
        field_name: str
    ) -> float:
        """Check if ASCII and JSON agree for a field."""
        # Return 1.0 if match, 0.0 if mismatch, 0.5 if partial
```

**Dependencies:**
- ScreenParser (Layer 2)
- JSONReader (Layer 2)
- GameState dataclass

**Conflict Resolution Rules:**
- **Health**: Prefer JSON (always accurate), validate ASCII within ±5
- **Thirst/Hunger**: Prefer ASCII (immediate), JSON may be delayed
- **Inventory**: JSON is source of truth (ASCII only shows partial)
- **Location**: ASCII is source of truth (JSON may not update instantly)

**Consistency Scoring:**
- 1.0 = Perfect agreement between sources
- 0.8-0.9 = Minor discrepancies (acceptable)
- <0.7 = Major inconsistency, log warning for investigation

---

### 4.3 Layer 3: Knowledge Layer

**Component: KnowledgeBase**

**Purpose:** Load and provide access to CDDA game knowledge (mechanics, items, recipes, guides).

**Why It Exists:** Claude needs to understand CDDA rules to make intelligent decisions. KnowledgeBase stores and retrieves this information.

**Responsibilities:**
- Load knowledge files from disk (JSON, markdown)
- Provide query interface (get knowledge by tags)
- Cache loaded knowledge for performance
- Handle missing/corrupted knowledge files gracefully

**Key Methods:**

```python
class KnowledgeBase:
    """Storage and retrieval for CDDA game knowledge."""

    def __init__(self, knowledge_path: Path):
        self.knowledge_path = knowledge_path
        self.cache = {}

    def load_knowledge(self, tags: List[str]) -> str:
        """
        Load all knowledge files matching given tags.

        Args:
            tags: Context tags like ["thirst_mechanics", "water_sources"]

        Returns:
            Combined text from all matching files, formatted for Claude prompt

        Example output:
            "THIRST SYSTEM: Thirst increases every 30 minutes...
             WATER SOURCES: Clean water, toilet water, river water..."
        """

    def get_keybinding(self, action: str) -> str:
        """Look up keyboard key for an action."""
        # Example: get_keybinding("examine") -> "e"

    def get_survival_guide(self, scenario: str) -> str:
        """Get strategy guide for specific scenario."""
        # Example: scenario="early_game" -> "Day 1: Find water..."
```

**Dependencies:**
- json (stdlib)
- pathlib (stdlib)

**Tag System:**
Each knowledge file has tags. ContextAnalyzer selects tags based on game state, KnowledgeBase loads matching files.

**Example Tags:**
- `thirst_mechanics` → thirst_system.json
- `combat` → combat_tactics.md
- `crafting` → early_game_crafting.json, recipes/food_recipes.json

**Caching:**
- Knowledge files cached after first load (don't change during session)
- Formatted prompts cached by tag combination for speed

---

**Component: ContextAnalyzer**

**Purpose:** Analyze current game state and determine what knowledge is relevant.

**Why It Exists:** Claude has token limits. We can't send the entire knowledge base every turn. ContextAnalyzer intelligently selects what's needed.

**Responsibilities:**
- Analyze GameState to identify current situation
- Select relevant knowledge tags
- Prioritize urgent needs (critical thirst > nice-to-have recipes)
- Limit knowledge size to fit Claude context window

**Key Methods:**

```python
class ContextAnalyzer:
    """Determines what knowledge is relevant for current situation."""

    def analyze_situation(self, state: GameState) -> List[str]:
        """
        Analyze game state and return relevant knowledge tags.

        Logic:
        - If thirst > "Very Thirsty" → HIGH priority: ["thirst_mechanics", "water_sources"]
        - If visible_threats → HIGH priority: ["combat_tactics"]
        - If near crafting station → MEDIUM priority: ["crafting"]
        - Always include: ["basic_survival", "keybindings"]

        Returns:
            List of tags ordered by priority (most urgent first)
        """

    def _assess_urgency(self, state: GameState) -> Dict[str, int]:
        """Calculate urgency scores for different needs."""
        # Thirst "Dehydrated" = urgency 10 (life-threatening)
        # Hunger "Hungry" = urgency 5 (important but not critical)
        # Morale low = urgency 2 (nice to fix)
```

**Dependencies:**
- GameState dataclass

**Context Selection Rules (Priority-Based):**

1. **CRITICAL (Always Include)**:
   - Health < 30 → combat_tactics, healing
   - Thirst "Dehydrated" → thirst_mechanics, water_sources
   - Hunger "Starving" → food_finding, eating

2. **IMPORTANT (Include If Space)**:
   - Thirst "Very Thirsty" → thirst_mechanics
   - Hunger "Very Hungry" → food_sources
   - Threats visible → combat_tactics

3. **USEFUL (Include If Space)**:
   - Near items → item_identification
   - Near crafting station → crafting_recipes

4. **BASELINE (Always Include)**:
   - basic_survival (core mechanics)
   - keybindings (how to perform actions)

**Token Budget Management:**
- Target: <50K tokens for knowledge (leaves 150K for state + reasoning)
- Each knowledge file ~2-5K tokens
- Limit to top 10 priority tags

---

### 4.4 Layer 4: Decision Layer

**Component: AIInterface**

**Purpose:** Interface with Claude Code CLI to get AI decisions.

**Why It Exists:** Isolates all LLM interaction in one place. Makes it easy to swap Claude for other models later.

**Responsibilities:**
- Build prompts combining state + knowledge + goal
- Call Claude Code CLI via subprocess
- Parse Claude's response (action + reasoning)
- Handle API errors and retries

**Key Methods:**

```python
class AIInterface:
    """Communicates with Claude Code CLI for AI decisions."""

    def query_claude(
        self,
        state: GameState,
        knowledge: str,
        goal: str
    ) -> Dict[str, str]:
        """
        Ask Claude to make a decision.

        Args:
            state: Current game state
            knowledge: Relevant knowledge from KnowledgeBase
            goal: High-level objective (e.g., "survive 3 days")

        Returns:
            {
                "action": "e",  # Single keypress
                "reasoning": "Player is thirsty. Should examine nearby water bottle."
            }
        """

    def _build_prompt(self, state: GameState, knowledge: str, goal: str) -> str:
        """
        Construct prompt for Claude.

        Format:
        ---
        GOAL: {goal}

        CURRENT STATE:
        {state formatted as readable text}

        KNOWLEDGE:
        {knowledge}

        INSTRUCTION:
        You are playing CDDA. Based on the state and knowledge, what single keypress should you make next?
        Respond in JSON: {"action": "key", "reasoning": "explanation"}
        ---
        """

    def _call_claude_cli(self, prompt: str) -> str:
        """Execute Claude Code CLI as subprocess."""
        # subprocess.run(["claude-code", prompt])
        # Parse JSON response
```

**Dependencies:**
- subprocess (stdlib)
- json (stdlib)

**Error Handling:**
- API timeout → Retry up to 3 times
- Invalid JSON response → Retry with clarifying prompt
- Claude suggests invalid keypress → Log error, ask for valid alternative

**Prompt Engineering Best Practices:**
- Clear goal statement upfront
- Structured format (STATE / KNOWLEDGE / INSTRUCTION)
- Request JSON output for reliable parsing
- Include examples of good decisions in knowledge base

---

**Component: DecisionEngine**

**Purpose:** Orchestrate the entire decision loop. This is the "brain" coordinating all other components.

**Why It Exists:** Something needs to tie together perception → knowledge → decision → execution. DecisionEngine is the main loop.

**Responsibilities:**
- Run main decision loop (until goal achieved or failure)
- Coordinate all layers (get state, get knowledge, make decision, execute)
- Track goal progress
- Handle errors and recovery
- Coordinate with DecisionLogger

**Key Methods:**

```python
class DecisionEngine:
    """Orchestrates the autonomous decision loop."""

    def __init__(
        self,
        terminal: TerminalController,
        state_composer: StateComposer,
        knowledge_base: KnowledgeBase,
        context_analyzer: ContextAnalyzer,
        ai_interface: AIInterface,
        logger: DecisionLogger
    ):
        # Inject all dependencies (dependency injection pattern)

    def run_session(self, goal: str, max_turns: int = 1000) -> None:
        """
        Main loop: run autonomous gameplay until goal or max turns.

        Pseudocode:
        1. while turn < max_turns and not goal_achieved():
        2.     state = get_current_state()
        3.     context_tags = analyze_context(state)
        4.     knowledge = load_knowledge(context_tags)
        5.     decision = query_ai(state, knowledge, goal)
        6.     execute_action(decision["action"])
        7.     log_decision(state, decision)
        8.     turn += 1
        """

    def get_current_state(self) -> GameState:
        """Get unified game state from perception layer."""
        # Calls ScreenCapture, ScreenParser, JSONReader, StateComposer

    def execute_action(self, action: str) -> None:
        """Send keypress to game via TerminalController."""

    def check_goal_progress(self, state: GameState) -> bool:
        """Check if goal is achieved (e.g., 3 days survived)."""
        # For "survive 3 days": check if world_time >= 4320 minutes
```

**Dependencies:**
- All Layer 1-3 components (full system orchestration)
- AIInterface (Layer 4)
- DecisionLogger (cross-cutting)

**Goal Tracking:**
- "survive 3 days" → Check `state.world_time >= 4320` (3 days * 24 hours * 60 minutes)
- "find vehicle" → Check `"vehicle" in state.visible_items`
- Future: Support complex multi-stage goals

**Error Recovery:**
- Game crash → TerminalController.restart(), resume from last known turn
- Invalid action → Re-query Claude with error message
- Stuck in loop (same action 10 times) → Log warning, ask Claude for different approach

---

**Component: GoalManager**

**Purpose:** Track and manage high-level goals (V2 feature, basic implementation for MVP).

**Why It Exists:** Goals like "survive 3 days" need progress tracking and success detection.

**Responsibilities (MVP):**
- Parse goal string into checkable condition
- Check goal completion each turn
- Report progress (optional, for logging)

**Key Methods:**

```python
class GoalManager:
    """Tracks progress toward high-level goals."""

    def __init__(self, goal_description: str):
        self.goal = goal_description
        self.start_time = None

    def is_complete(self, state: GameState) -> bool:
        """Check if goal has been achieved."""
        # Simple string matching for MVP
        if "survive 3 days" in self.goal.lower():
            return state.world_time >= 4320

    def get_progress(self, state: GameState) -> str:
        """Return human-readable progress."""
        # "Day 1.5 / 3.0 (50% complete)"
```

**V2 Enhancements:**
- Multi-stage goals: "Find vehicle, then reach city"
- Goal decomposition: Break complex goals into sub-goals
- Adaptive goals: Adjust based on situation (if injured, prioritize healing)

---

### 4.5 Layer 5: Cross-Cutting Concerns

**Component: DecisionLogger**

**Purpose:** Log all decisions, state snapshots, and errors for debugging and demo narration.

**Why It Exists:** Observability is critical for debugging AI behavior and creating demo video narration.

**Responsibilities:**
- Log every decision with full context
- Log errors and warnings
- Write to JSONL files (append-only)
- Provide query interface for analysis (V2)

**Key Methods:**

```python
class DecisionLogger:
    """Logs all decisions and state changes."""

    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
        self.current_session_file = None

    def start_session(self) -> None:
        """Create new log file for this session."""
        # Filename: session_20251012_143210.jsonl

    def log_decision(
        self,
        turn: int,
        state: GameState,
        context_tags: List[str],
        reasoning: str,
        action: str,
        execution_time_ms: int
    ) -> None:
        """
        Log a single decision with full context.

        Writes JSON line:
        {
            "turn": 45,
            "timestamp": "2025-10-12T14:32:10Z",
            "state_snapshot": {...},
            "context_tags": [...],
            "ai_reasoning": "...",
            "action_taken": "e",
            "execution_time_ms": 3421
        }
        """

    def log_error(self, error_type: str, message: str) -> None:
        """Log errors and warnings."""
```

**Dependencies:**
- json (stdlib)
- pathlib (stdlib)
- datetime (stdlib)

**Log Retention:**
- Keep all session logs (useful for analysis)
- Typical session: 100-300 turns = 100-300 KB
- 100 sessions = ~10-30 MB (trivial storage)

**Analysis Use Cases (Manual for MVP, Automated in V2):**
- Demo narration: Read logs, script voiceover explaining AI reasoning
- Debugging: Filter for errors, find turn where behavior changed
- Performance: Analyze execution_time_ms, find slow decisions

---

### 4.6 Component Interaction Summary

**Single Turn Flow (Numbered Steps):**

1. **DecisionEngine** calls **StateComposer**.get_current_state()
2. **StateComposer** calls **ScreenCapture**.capture_screen()
3. **ScreenCapture** calls **TerminalController**.process.before (pexpect)
4. **ScreenCapture** returns ASCII text to **StateComposer**
5. **StateComposer** calls **ScreenParser**.parse_state(ascii_text)
6. **ScreenParser** returns parsed_data to **StateComposer**
7. **StateComposer** calls **JSONReader**.read_save_file()
8. **JSONReader** returns json_data to **StateComposer**
9. **StateComposer** merges data, returns **GameState** to **DecisionEngine**
10. **DecisionEngine** calls **ContextAnalyzer**.analyze_situation(state)
11. **ContextAnalyzer** returns context_tags to **DecisionEngine**
12. **DecisionEngine** calls **KnowledgeBase**.load_knowledge(tags)
13. **KnowledgeBase** returns knowledge_text to **DecisionEngine**
14. **DecisionEngine** calls **AIInterface**.query_claude(state, knowledge, goal)
15. **AIInterface** builds prompt, calls Claude CLI, returns {action, reasoning}
16. **DecisionEngine** calls **TerminalController**.send_keypress(action)
17. **TerminalController** sends keypress via pexpect
18. **DecisionEngine** calls **DecisionLogger**.log_decision(all_data)
19. **DecisionLogger** writes JSONL entry
20. Loop back to step 1

**Dependency Graph (Who Uses Who):**

```
CLI (Layer 5)
  └─> DecisionEngine (Layer 4)
       ├─> AIInterface (Layer 4)
       ├─> GoalManager (Layer 4)
       ├─> ContextAnalyzer (Layer 3)
       │    └─> KnowledgeBase (Layer 3)
       ├─> StateComposer (Layer 2)
       │    ├─> ScreenCapture (Layer 2)
       │    │    └─> TerminalController (Layer 1)
       │    ├─> ScreenParser (Layer 2)
       │    └─> JSONReader (Layer 2)
       ├─> TerminalController (Layer 1)
       └─> DecisionLogger (Cross-Cutting)
```

**No Circular Dependencies:** Lower layers never import higher layers (clean architecture).

## 5. Architecture Decision Records

This section documents key architectural decisions with context, alternatives considered, and rationale.

### ADR-001: Terminal Automation Library - pexpect Selected

**Date:** 2025-10-11
**Status:** Accepted
**Decider:** Collaborative (research + user validation)

**Context:**
Need to programmatically control CDDA running in a terminal: spawn process, send keypresses, read output.

**Options Considered:**

1. **pexpect** (Python terminal automation)
   - Pros: Industry standard, 21M+ weekly downloads, excellent documentation, simple API, proven reliability
   - Cons: Python-only (but we're using Python anyway)
   - Score: 19/20 (weighted)

2. **tmux + libtmux** (terminal multiplexer)
   - Pros: Visual debugging (can attach to tmux session), screen scraping built-in
   - Cons: Extra dependency (tmux binary), more complex setup, overkill for needs
   - Score: 16/20

3. **PTY/ptyprocess** (low-level pseudoterminal)
   - Pros: Maximum control, no high-level library dependency
   - Cons: Much more complex code, would need to reimplement pexpect features
   - Score: 12/20

**Decision:** Selected **pexpect**

**Rationale:**
- Best fit for beginner developer (excellent docs, simple API)
- Proven reliability (widely used in automation projects)
- Adequate for all MVP requirements (spawn, send keys, read output)
- Fast implementation (meet 2-3 week timeline)

**Consequences:**
- Positive: Quick development, fewer bugs, good community support
- Negative: Python-specific (but not a concern for this project)
- Neutral: Industry-standard choice, no surprises

**Rejected Options:**
- tmux: Extra complexity for minimal visual debugging benefit (logs provide same info)
- PTY: Too low-level, would slow development with no benefit for MVP

---

### ADR-002: CLI Framework - click Selected

**Date:** 2025-10-12
**Status:** Accepted
**Decider:** Agent recommendation + user approval

**Context:**
Need command-line argument parsing and command structure for CDDAi CLI.

**Options Considered:**

1. **argparse** (Python stdlib)
   - Pros: No external dependency, adequate for basic CLI
   - Cons: Verbose code, less readable, manual help text

2. **click** (decorator-based CLI framework)
   - Pros: Clean syntax, automatic help, 75M+ weekly downloads, excellent docs
   - Cons: One external dependency
   - Recommended

3. **typer** (modern type-hint-based)
   - Pros: Uses Python type hints, very clean
   - Cons: Newer library, smaller community

**Decision:** Selected **click**

**Rationale:**
- Industry standard for Python CLIs (Flask, AWS CLI use it)
- Decorator syntax is beginner-friendly and self-documenting
- Excellent error messages out of the box
- Extensible for future V2 features (copilot subcommand)

**Consequences:**
- Positive: Clean code, automatic help generation, professional CLI UX
- Negative: One more dependency (but well-maintained, stable)
- Neutral: Standard choice, meets expectations

---

### ADR-003: Configuration Management - Hybrid Approach

**Date:** 2025-10-12
**Status:** Accepted
**Decider:** Agent recommendation + user approval

**Context:**
Need to configure CDDA path, knowledge base location, API settings, and per-run options.

**Options Considered:**

1. **CLI arguments only**
   - Pros: Simple, explicit
   - Cons: Verbose for many options, poor UX for repeated runs

2. **Config file only (YAML)**
   - Pros: Set once, run easily
   - Cons: Less flexible for per-run overrides

3. **Hybrid: Config file + env vars + CLI args** (RECOMMENDED)
   - Config file: `~/.cddai/config.yaml` for paths and defaults
   - Environment variables: API keys (secure)
   - CLI arguments: Per-run options (goals, debug flags)
   - Pros: Best UX, secure for secrets, flexible
   - Cons: More complex implementation

**Decision:** Selected **Hybrid approach**

**Rationale:**
- Best user experience for beginners (set up once in config, override as needed)
- Security best practice (API keys in env vars, not committed to git)
- Flexibility for different use cases (demo vs development vs testing)

**Precedence Order:**
1. CLI args (highest priority - explicit user intent)
2. Environment variables (medium - session-specific)
3. Config file (lowest - defaults)

**Consequences:**
- Positive: Professional UX, secure, flexible
- Negative: Slightly more code (but click makes it easy)
- Neutral: Standard pattern in modern CLIs

---

### ADR-004: Knowledge Storage - File-Based for MVP

**Date:** 2025-10-12
**Status:** Accepted (MVP), Superseded by Vector DB in V2
**Decider:** Agent recommendation + user approval

**Context:**
Need to store CDDA game knowledge (mechanics, items, recipes, guides) for AI decision-making.

**Options Considered:**

1. **Vector database** (Chroma, Pinecone, Weaviate)
   - Pros: Semantic search, finds relevant info automatically
   - Cons: Setup complexity, overkill for <100 knowledge files, adds dependencies

2. **File-based** (JSON + markdown) - RECOMMENDED FOR MVP
   - Pros: Simple, human-editable, version-controllable, fast enough (<1ms I/O)
   - Cons: No semantic search, manual tagging system

3. **SQLite database**
   - Pros: Queryable, relational
   - Cons: No semantic search, schema overhead, not human-readable

**Decision:** Selected **File-based for MVP**, plan vector DB for V2

**Rationale:**
- Adequate performance for MVP (<100 files, <1s retrieval per NFR002)
- Human-editable (easy to correct/update knowledge)
- Version control friendly (git tracks changes)
- Fastest implementation (meet 2-3 week timeline)
- Clear upgrade path to V2 (replace KnowledgeBase component, same interface)

**V2 Upgrade Trigger:**
- Knowledge base exceeds ~100 files
- Need semantic search ("find info about thirst" without exact tag match)
- Multi-modal knowledge (images, videos)

**Consequences:**
- Positive: Simple implementation, easy debugging, fast iteration
- Negative: Manual tagging required (but good for MVP to understand patterns)
- Neutral: Standard MVP approach (file-based → database as project grows)

---

### ADR-005: Architecture Style - Monolithic Layered

**Date:** 2025-10-12
**Status:** Accepted
**Decider:** Agent recommendation + user approval

**Context:**
Determine overall system architecture: monolith vs microservices, layered vs other patterns.

**Options Considered:**

1. **Microservices**
   - Separate services: perception-service, decision-service, execution-service
   - Pros: Independently scalable, technology diversity
   - Cons: Massive overkill for portfolio demo, network overhead, deployment complexity
   - Rejected: Wrong scale for MVP

2. **Monolithic Layered** (RECOMMENDED)
   - Single Python process, organized into 5 layers
   - Pros: Simple, fast (no network), easy to debug, appropriate for scale
   - Cons: Can't scale horizontally (but don't need to)
   - Recommended

3. **Plugin Architecture**
   - Core + pluggable components
   - Pros: Extensible
   - Cons: Over-engineering for MVP, slows development

**Decision:** Selected **Monolithic Layered Architecture**

**Layer Definitions:**
1. **Execution Layer**: Terminal control (pexpect)
2. **Perception Layer**: State capture and parsing
3. **Knowledge Layer**: Knowledge storage and retrieval
4. **Decision Layer**: AI orchestration
5. **CLI Layer**: User interface

**Rationale:**
- **Right-sized**: Appropriate complexity for MVP scope
- **Fast development**: No distributed system concerns
- **Easy debugging**: All code in one process, single debugger session
- **Performance**: Function calls, no network latency
- **Testability**: Each layer tested independently

**Clean Architecture Principles:**
- Lower layers never depend on higher layers
- Dependencies point inward (CLI → Decision → Knowledge → Perception → Execution)
- Each layer has single responsibility

**Consequences:**
- Positive: Fast MVP development, simple debugging, good performance
- Negative: Can't horizontally scale (not a concern for demo)
- Neutral: Standard architecture for this class of application

---

### ADR-006: Progress Indication - Live Output to stdout

**Date:** 2025-10-12
**Status:** Accepted
**Decider:** Agent recommendation + user approval

**Context:**
Determine how CDDAi shows progress during long-running gameplay sessions (hours).

**Options Considered:**

1. **Live progress output** (RECOMMENDED)
   - Print decision to stdout each turn: "Turn 45: Examining water bottle (thirst: critical)"
   - Pros: Real-time observability, useful for debugging, demo narration
   - Cons: Can be verbose (mitigated with --quiet flag)

2. **Spinner/Progress bar**
   - Just show "Running... Turn 45"
   - Pros: Clean, minimal
   - Cons: No insight into AI behavior, poor debugging

3. **Silent + log file only**
   - No stdout, everything in logs
   - Pros: Clean output
   - Cons: No real-time feedback, can't tell if stuck

**Decision:** Selected **Live progress output** with optional `--quiet` flag

**Output Format:**
```
[Turn 045] [14:32:10] [Action: e] Examining nearby items to find water
  ├─ Reasoning: Player thirsty (90min since last water), bottle visible
  ├─ State: Health 95 | Thirst: Thirsty | Location: Shelter
  └─ Execution: 3.4s
```

**Rationale:**
- Essential for demo video creation (need to understand AI decisions)
- Helpful for debugging (see exactly when behavior changes)
- Beginner-friendly (can watch AI learn the game)
- Optional quiet mode for production runs

**Consequences:**
- Positive: Excellent observability, demo-ready output
- Negative: Verbose logs (mitigated with --quiet, log rotation)
- Neutral: Can pipe to file if needed: `cddai agent > session.log`

---

## 6. Implementation Guidance

This section provides practical guidance for implementing each component, including code structure, patterns, and gotchas.

### 6.1 Recommended Implementation Order

Implement components in dependency order (bottom layer first) to enable incremental testing:

**Phase 1: Foundation (Days 1-3)**
1. Project setup (venv, git, directory structure)
2. TerminalController (Layer 1) - get CDDA spawning
3. ScreenCapture (Layer 2) - read terminal output
4. Basic integration test: spawn CDDA, capture screen, print output

**Phase 2: Perception (Days 4-6)**
5. ScreenParser (Layer 2) - parse vitals from fixtures
6. JSONReader (Layer 2) - read save file
7. StateComposer (Layer 2) - merge into GameState
8. Integration test: capture + parse real CDDA session

**Phase 3: Intelligence (Days 7-10)**
9. KnowledgeBase (Layer 3) - load JSON files
10. ContextAnalyzer (Layer 3) - tag selection logic
11. AIInterface (Layer 4) - Claude integration
12. Integration test: Get state → select knowledge → query Claude → print decision

**Phase 4: Agent Loop (Days 11-14)**
13. DecisionEngine (Layer 4) - main loop orchestration
14. GoalManager (Layer 4) - basic goal tracking
15. DecisionLogger (Cross-cutting) - JSONL logging
16. End-to-end test: Run 10-turn autonomous session

**Phase 5: CLI and Polish (Days 15-17)**
17. CLI commands (Layer 5) - click-based interface
18. Configuration management - YAML config file
19. Error handling and recovery
20. Demo run: 3-day survival attempt

**Phase 6: Demo Prep (Days 18-21)**
21. Multiple 3-day runs to achieve 80% success rate
22. Record successful run
23. Generate narration script from logs
24. Video editing and portfolio integration

### 6.2 Dependency Injection Pattern

Use dependency injection throughout for testability. Example:

**Bad (Hard to Test):**
```python
class DecisionEngine:
    def __init__(self):
        self.terminal = TerminalController()  # Can't mock in tests
        self.ai = AIInterface()                # Can't mock Claude calls
```

**Good (Testable):**
```python
class DecisionEngine:
    def __init__(
        self,
        terminal: TerminalController,
        ai_interface: AIInterface,
        logger: DecisionLogger
    ):
        self.terminal = terminal      # Injected, can pass mock in tests
        self.ai = ai_interface        # Injected, can pass mock in tests
        self.logger = logger          # Injected, can pass mock in tests
```

**Benefits:**
- Unit tests: Pass mocks, test DecisionEngine logic in isolation
- Integration tests: Pass real components, test full system
- Flexibility: Easy to swap components (e.g., different AI provider)

### 6.3 Error Handling Patterns

**Pattern 1: Retry with Backoff (Transient Errors)**

```python
def query_claude_with_retry(prompt: str, max_retries: int = 3) -> str:
    """Query Claude with exponential backoff on timeout."""
    for attempt in range(max_retries):
        try:
            return call_claude_cli(prompt)
        except TimeoutError:
            wait_time = 2 ** attempt  # 1s, 2s, 4s
            logger.warning(f"Claude timeout, retry {attempt+1}/{max_retries} in {wait_time}s")
            time.sleep(wait_time)
    raise RuntimeError("Claude API timeout after retries")
```

**When to Use:** Network calls, Claude API, external services

---

**Pattern 2: Graceful Degradation (Non-Critical Failures)**

```python
def get_item_definition(item_id: str) -> Dict[str, Any]:
    """Get item definition, return minimal info if file missing."""
    try:
        with open(f"data/items/{item_id}.json") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"Item definition not found: {item_id}, using defaults")
        return {"id": item_id, "name": item_id, "type": "unknown"}
```

**When to Use:** Optional data, non-critical features, knowledge gaps

---

**Pattern 3: Fail Fast (Critical Errors)**

```python
def spawn_game(cdda_path: Path) -> None:
    """Spawn CDDA, fail immediately if path invalid."""
    if not cdda_path.exists():
        raise FileNotFoundError(
            f"CDDA executable not found: {cdda_path}\n"
            f"Please check ~/.cddai/config.yaml and verify path."
        )
    # Continue with spawn logic...
```

**When to Use:** Configuration errors, setup failures, invalid preconditions

---

### 6.4 Testing Strategy by Layer

**Layer 1 (Execution) Testing:**
- **Unit**: Mock pexpect.spawn, verify send/receive logic
- **Integration**: Spawn real CDDA, verify process lifecycle
- **Fixtures**: Reusable TerminalController instance for other tests

**Layer 2 (Perception) Testing:**
- **Unit**: Golden files with sample ASCII screens, verify parsing accuracy
- **Integration**: Capture real CDDA screen, verify all fields parsed
- **Regression**: Save ASCII snapshots, detect parsing regressions

**Layer 3 (Knowledge) Testing:**
- **Unit**: Mock file reads, verify tag selection logic
- **Integration**: Load real knowledge files, verify formatting
- **Coverage**: Ensure all knowledge files loadable, no corrupt JSON

**Layer 4 (Decision) Testing:**
- **Unit**: Mock AIInterface, verify orchestration logic
- **Integration**: Real Claude calls (expensive, run sparingly)
- **Mocking Claude**: Return fixture responses for repeatable tests

**Layer 5 (CLI) Testing:**
- **Unit**: Use click.testing.CliRunner, verify command parsing
- **Integration**: Run full CLI with mock DecisionEngine
- **E2E**: Minimal (expensive), just smoke test

**Cross-Cutting (Logging) Testing:**
- **Unit**: Verify log format, JSONL validity
- **Integration**: Run session, verify all turns logged

**Testing Priorities for MVP:**
1. High: Layer 2 (perception) - bugs here corrupt all downstream decisions
2. High: Layer 4 (decision) - orchestration bugs cause crashes
3. Medium: Layer 3 (knowledge) - affects decision quality
4. Low: Layer 1, 5 - simple, fewer edge cases

### 6.5 Configuration File Structure

**Location:** `~/.cddai/config.yaml`

**Example:**

```yaml
# CDDAi Configuration File
# Generated on first run, edit as needed

# Path to CDDA executable
cdda_path: /Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles

# Knowledge base location (relative or absolute)
knowledge_base_path: ~/cddai/data/knowledge_base

# Logging configuration
logging:
  level: INFO  # DEBUG | INFO | WARNING | ERROR
  log_dir: ~/cddai/logs

# Claude API configuration (use env var CLAUDE_API_KEY for key)
claude:
  model: claude-sonnet-4.5
  timeout_seconds: 30
  max_retries: 3

# Session defaults
session:
  max_turns: 1000
  decision_delay_ms: 100  # Delay between turns for observation

# Development flags
dev:
  debug_mode: false
  save_screenshots: false  # Save ASCII snapshots for debugging
```

**Loading Logic:**

```python
def load_config() -> Dict[str, Any]:
    """Load config with precedence: CLI args > env vars > config file > defaults."""
    config_path = Path.home() / ".cddai" / "config.yaml"

    if not config_path.exists():
        # First run: create default config
        create_default_config(config_path)

    with open(config_path) as f:
        config = yaml.safe_load(f)

    # Override with environment variables
    if "CDDA_PATH" in os.environ:
        config["cdda_path"] = os.environ["CDDA_PATH"]

    return config
```

### 6.6 Code Organization and Module Structure

See Section 7 (Proposed Source Tree) for detailed directory structure.

**Import Conventions:**
- Use absolute imports: `from cddai.perception.screen_parser import ScreenParser`
- Avoid circular imports: Lower layers never import higher layers
- Group imports: stdlib, third-party, local

**Module Documentation:**
- Every module has docstring explaining purpose
- Every public class/function has docstring
- Complex logic has inline comments

**Type Hints:**
- Use throughout for beginner clarity
- Run mypy for static type checking
- Example: `def parse_state(screen_text: str) -> Dict[str, Any]:`

### 6.7 Performance Considerations

**Bottleneck: Claude API Calls (Target: <3s per call)**
- Use concise prompts (fewer tokens = faster response)
- Cache knowledge formatting (don't rebuild every turn)
- Consider batch decisions for V2 (decide next 5 actions)

**File I/O (Target: <1s knowledge retrieval)**
- Cache knowledge files after first load
- Use lazy loading (don't load all files on startup)
- Profile actual I/O times, optimize if needed

**Screen Capture (Target: <500ms per turn)**
- Wait for stable output (100ms no new text)
- Don't capture entire history, just current screen
- Strip ANSI codes efficiently (compiled regex)

**Memory Usage (Not a constraint for MVP)**
- Typical session: <100MB RAM
- No memory leaks expected (Python GC handles cleanup)
- Monitor if sessions run >8 hours

## 7. Proposed Source Tree

```
cddai/
├── .gitignore                    # Ignore venv/, logs/, __pycache__
├── README.md                     # Project overview, setup instructions
├── pyproject.toml                # Python project metadata (optional for MVP)
├── requirements.txt              # Dependency list: pexpect, click, PyYAML, pytest
│
├── src/cddai/                    # Main source code
│   ├── __init__.py               # Package marker
│   ├── __main__.py               # Entry point: python -m cddai
│   │
│   ├── cli/                      # Layer 5: CLI Interface
│   │   ├── __init__.py
│   │   ├── commands.py           # Click-based CLI commands
│   │   └── config.py             # Configuration loading (YAML + env vars)
│   │
│   ├── decision/                 # Layer 4: Decision Layer
│   │   ├── __init__.py
│   │   ├── decision_engine.py    # Main decision loop orchestrator
│   │   ├── ai_interface.py       # Claude Code CLI integration
│   │   └── goal_manager.py       # Goal tracking and completion checking
│   │
│   ├── knowledge/                # Layer 3: Knowledge Layer
│   │   ├── __init__.py
│   │   ├── knowledge_base.py     # Knowledge storage and retrieval
│   │   └── context_analyzer.py   # Situation analysis and tag selection
│   │
│   ├── perception/               # Layer 2: Perception Layer
│   │   ├── __init__.py
│   │   ├── screen_capture.py     # ASCII terminal capture
│   │   ├── screen_parser.py      # Parse ASCII to structured data
│   │   ├── json_reader.py        # Read CDDA JSON files
│   │   └── state_composer.py     # Merge ASCII + JSON into GameState
│   │
│   ├── execution/                # Layer 1: Execution Layer
│   │   ├── __init__.py
│   │   └── terminal_controller.py # pexpect-based terminal control
│   │
│   ├── logging/                  # Cross-Cutting: Observability
│   │   ├── __init__.py
│   │   └── decision_logger.py    # JSONL decision logging
│   │
│   └── models/                   # Shared data models
│       ├── __init__.py
│       └── game_state.py         # GameState dataclass
│
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── conftest.py               # pytest fixtures
│   │
│   ├── unit/                     # Unit tests (fast, isolated)
│   │   ├── test_screen_parser.py
│   │   ├── test_json_reader.py
│   │   ├── test_context_analyzer.py
│   │   └── test_decision_engine.py
│   │
│   ├── integration/              # Integration tests (slower, real components)
│   │   ├── test_perception_layer.py
│   │   ├── test_knowledge_layer.py
│   │   └── test_full_turn.py
│   │
│   └── fixtures/                 # Test data
│       ├── sample_screens/       # ASCII screen captures
│       ├── sample_json/          # CDDA JSON files
│       └── sample_knowledge/     # Knowledge files
│
├── data/                         # Runtime data (not in git)
│   ├── knowledge_base/           # Game knowledge files
│   │   ├── mechanics/
│   │   │   ├── hunger_system.json
│   │   │   ├── thirst_system.json
│   │   │   └── health_damage.json
│   │   ├── items/
│   │   │   ├── food_items.json
│   │   │   └── water_sources.json
│   │   ├── recipes/
│   │   │   └── early_game_crafting.json
│   │   ├── keybindings/
│   │   │   └── cdda_controls.json
│   │   └── guides/
│   │       ├── early_survival_guide.md
│   │       └── combat_tactics.md
│   │
│   └── cdda_data/                # Symlink to CDDA data directory (optional)
│       └── save/                 # CDDA save files
│
├── logs/                         # Session logs (not in git)
│   ├── session_20251012_143210.jsonl
│   └── session_20251012_151530.jsonl
│
├── docs/                         # Documentation
│   ├── PRD.md                    # Product requirements (from planning phase)
│   ├── solution-architecture.md  # This document
│   ├── tech-spec-epic-1.md       # Epic 1 technical spec
│   ├── tech-spec-epic-2.md       # Epic 2 technical spec
│   └── development-log.md        # Development notes and decisions
│
└── scripts/                      # Utility scripts
    ├── setup.sh                  # Initial setup (create venv, install deps)
    └── extract_knowledge.py      # Extract knowledge from CDDA data files
```

**Key Directory Explanations:**

**`src/cddai/`**: All production code, organized by layer
- **Why separate layers**: Clear separation of concerns, easy to find code
- **Why `models/` separate**: GameState used across layers, avoids circular imports

**`tests/`**: Separate unit and integration tests
- **Why split**: Unit tests run fast (seconds), integration tests slower (minutes)
- **fixtures/**: Reusable test data (sample screens, JSON, knowledge)

**`data/`**: Runtime data (NOT in git, too large)
- **knowledge_base/**: Curated game knowledge (JSON + markdown)
- **cdda_data/**: Optional symlink to CDDA installation for JSON reading

**`logs/`**: Decision logs (NOT in git, generated during runs)
- **JSONL files**: One per session, named with timestamp

**`docs/`**: All documentation (IN git, part of deliverables)
- **PRD.md**: Product requirements from planning phase
- **solution-architecture.md**: This document
- **tech-spec-epic-*.md**: Per-epic implementation specs

**`scripts/`**: Utility scripts for setup and maintenance
- **setup.sh**: One-command setup for new developer
- **extract_knowledge.py**: Parse CDDA data files into knowledge base

**Not Included (Out of Scope for MVP):**
- Docker files (local-only installation)
- CI/CD configs (GitHub Actions deferred to V2)
- Package distribution (no PyPI upload for MVP)

## 8. Testing Strategy

### 8.1 Testing Pyramid (Beginner Explanation)

The testing pyramid is a strategy for balancing different types of tests:

```
      /\          E2E Tests (Few, Slow, Expensive)
     /  \         - Full autonomous sessions
    /────\        - Real CDDA + Real Claude
   / Integration  - Verify system works together
  /   Tests    \
 /──────────────\ Unit Tests (Many, Fast, Cheap)
                  - Individual component logic
                  - Mocked dependencies
```

**Why This Shape?**
- **Many unit tests**: Fast feedback, catch bugs early, cheap to run
- **Fewer integration tests**: Verify components work together
- **Very few E2E tests**: Expensive (Claude API costs, time), just smoke tests

### 8.2 Unit Testing Strategy

**Target: 80%+ code coverage for core logic**

**What to Unit Test:**
- ScreenParser: Parsing logic with fixture ASCII screens
- ContextAnalyzer: Tag selection based on GameState
- JSONReader: JSON parsing with sample files
- GoalManager: Goal completion detection
- StateComposer: Data merging and validation logic

**What NOT to Unit Test:**
- pexpect calls (integration test instead)
- Claude API calls (integration test with mocks)
- File I/O (integration test with real files)

**Example Unit Test:**

```python
# tests/unit/test_screen_parser.py
import pytest
from cddai.perception.screen_parser import ScreenParser

def test_parse_vitals_healthy_state():
    """Test parsing when player is healthy."""
    screen_text = """
    Health: 100  Thirst: Quenched  Hunger: Full
    Location: Shelter
    """
    parser = ScreenParser()
    result = parser.parse_state(screen_text)

    assert result["health"] == 100
    assert result["thirst"] == "Quenched"
    assert result["hunger"] == "Full"
    assert result["location"] == "Shelter"

def test_parse_vitals_critical_thirst():
    """Test parsing when player is dehydrated."""
    screen_text = "Health: 95  Thirst: Dehydrated  Hunger: Hungry"
    parser = ScreenParser()
    result = parser.parse_state(screen_text)

    assert result["health"] == 95
    assert result["thirst"] == "Dehydrated"
    assert result["hunger"] == "Hungry"

def test_parse_vitals_unknown_health():
    """Test parsing when health is obscured."""
    screen_text = "Health: ???  Thirst: Thirsty"
    parser = ScreenParser()
    result = parser.parse_state(screen_text)

    assert result["health"] is None  # Unknown, rely on JSON
    assert result["thirst"] == "Thirsty"
```

**Fixture Files:**
- Save real CDDA screens in `tests/fixtures/sample_screens/`
- Name descriptively: `healthy_state.txt`, `critical_thirst.txt`
- Add new fixtures when bugs found (regression prevention)

### 8.3 Integration Testing Strategy

**Target: Test layer interactions, not individual units**

**Key Integration Tests:**

1. **Perception Layer Integration**
   - Spawn real CDDA, capture screen, parse state, read JSON, compose GameState
   - Verify consistency between ASCII and JSON
   - Detect parsing failures

2. **Knowledge Layer Integration**
   - Load real knowledge files
   - Test tag selection for various game states
   - Verify prompt formatting

3. **Decision Loop Integration**
   - Use mock AIInterface (return fixture Claude responses)
   - Run 10-turn session
   - Verify all components called in correct order
   - Check decision logs created

**Example Integration Test:**

```python
# tests/integration/test_perception_layer.py
import pytest
from pathlib import Path
from cddai.execution.terminal_controller import TerminalController
from cddai.perception.screen_capture import ScreenCapture
from cddai.perception.screen_parser import ScreenParser
from cddai.perception.json_reader import JSONReader
from cddai.perception.state_composer import StateComposer

@pytest.fixture
def cdda_session():
    """Fixture: Real CDDA session for integration tests."""
    cdda_path = Path("/Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles")
    if not cdda_path.exists():
        pytest.skip("CDDA not installed, skipping integration test")

    controller = TerminalController(cdda_path)
    controller.spawn_game()
    yield controller
    controller.close()

def test_full_perception_pipeline(cdda_session):
    """Test capturing, parsing, reading JSON, and composing state."""
    # Setup
    capture = ScreenCapture(cdda_session)
    parser = ScreenParser()
    json_reader = JSONReader(Path("~/.local/share/cataclysm-dda"))
    composer = StateComposer()

    # Execute
    screen_text = capture.capture_screen()
    ascii_data = parser.parse_state(screen_text)
    json_data = json_reader.read_save_file()
    game_state = composer.compose_state(ascii_data, json_data, turn=1)

    # Verify
    assert game_state.health is not None
    assert game_state.thirst is not None
    assert game_state.location is not None
    assert game_state.consistency_score > 0.7  # ASCII and JSON mostly agree
```

**Mocking Claude for Integration Tests:**

```python
# tests/integration/test_decision_loop.py
from unittest.mock import Mock

def test_decision_loop_10_turns(perception_mocks, knowledge_mocks):
    """Test 10-turn decision loop with mocked AI."""
    # Setup
    mock_ai = Mock()
    mock_ai.query_claude.return_value = {
        "action": "e",
        "reasoning": "Examine nearby items"
    }

    engine = DecisionEngine(
        terminal=Mock(),
        state_composer=perception_mocks,
        knowledge_base=knowledge_mocks,
        context_analyzer=Mock(),
        ai_interface=mock_ai,
        logger=Mock()
    )

    # Execute
    engine.run_session(goal="test", max_turns=10)

    # Verify
    assert mock_ai.query_claude.call_count == 10
    # More assertions...
```

### 8.4 End-to-End (E2E) Testing Strategy

**Target: Minimal E2E tests, just smoke tests**

**Why Minimal?**
- Expensive: Real Claude API calls cost money
- Slow: Full sessions take hours
- Fragile: CDDA game state randomness causes flakiness

**E2E Test Coverage:**
1. **Smoke test**: Run 5-turn autonomous session, verify no crashes
2. **That's it for MVP**: More testing is manual (actual demo runs)

**Manual Testing (Primary for MVP):**
- Run full 3-day survival sessions manually
- Observe AI behavior, tweak knowledge base
- Iterate until 80% success rate achieved
- Record successful runs for demo

### 8.5 Test Fixtures and Utilities

**Reusable Fixtures (tests/conftest.py):**

```python
# tests/conftest.py
import pytest
from pathlib import Path

@pytest.fixture
def sample_screen_healthy():
    """Fixture: ASCII screen showing healthy player state."""
    return Path("tests/fixtures/sample_screens/healthy_state.txt").read_text()

@pytest.fixture
def sample_screen_critical():
    """Fixture: ASCII screen showing critical thirst."""
    return Path("tests/fixtures/sample_screens/critical_thirst.txt").read_text()

@pytest.fixture
def sample_game_state():
    """Fixture: Sample GameState for testing."""
    return GameState(
        health=100,
        thirst="Quenched",
        hunger="Full",
        fatigue="Fresh",
        morale=0,
        location="Shelter",
        visible_items=[],
        visible_threats=[],
        inventory=[],
        skills={},
        world_time=0,
        turn_number=1,
        timestamp=datetime.now(),
        consistency_score=1.0
    )
```

### 8.6 Running Tests

**Run all tests:**
```bash
pytest
```

**Run only unit tests (fast):**
```bash
pytest tests/unit/
```

**Run with coverage report:**
```bash
pytest --cov=src/cddai --cov-report=html
```

**Run specific test file:**
```bash
pytest tests/unit/test_screen_parser.py
```

**Run with verbose output:**
```bash
pytest -v
```

### 8.7 Test-Driven Development (TDD) for MVP

**Recommended TDD Workflow:**

1. **Write failing test first** (defines expected behavior)
2. **Implement minimum code to pass** (simplest solution)
3. **Refactor if needed** (improve code quality)
4. **Repeat for next feature**

**Example TDD Cycle for ScreenParser:**

```python
# Step 1: Write failing test
def test_parse_health():
    parser = ScreenParser()
    result = parser.parse_state("Health: 95")
    assert result["health"] == 95  # FAILS: parse_state not implemented

# Step 2: Implement minimum code
class ScreenParser:
    def parse_state(self, text):
        match = re.search(r"Health:\s*(\d+)", text)
        return {"health": int(match.group(1))}
    # PASSES: Test now passes

# Step 3: Refactor (add edge cases, error handling)
def test_parse_health_unknown():
    parser = ScreenParser()
    result = parser.parse_state("Health: ???")
    assert result["health"] is None  # NEW TEST: drives error handling

# Repeat for thirst, hunger, location, etc.
```

**Benefits for Beginner Developer:**
- **Clear goals**: Test defines what "done" looks like
- **Confidence**: Green tests = working code
- **Regression prevention**: Tests catch future breaks
- **Documentation**: Tests show how to use code

## 8.8 Testing Specialist Handoff (Optional for V2)

**For MVP:** Basic testing strategy above is sufficient.

**For V2 (If Needed):** Engage test-architect specialist agent for:
- Comprehensive E2E testing framework
- Performance testing (decision latency benchmarks)
- Chaos testing (handle CDDA crashes, network failures)
- Property-based testing (hypothesis library)
- Visual regression testing (screen capture comparison)

**Trigger for Specialist:**
- Test suite becomes unwieldy (>5 minutes to run)
- Complex edge cases discovered during demo runs
- Need formal QA before production release (V3+)

## 9. Deployment and Operations

### 9.1 Development Environment Setup

**Prerequisites:**
- macOS (Darwin 25.0.0 or later)
- Python 3.11+ installed (`python3 --version`)
- CDDA latest stable installed
- Claude Code CLI access (already available)

**Setup Script (scripts/setup.sh):**

```bash
#!/bin/bash
# CDDAi Development Environment Setup

set -e  # Exit on error

echo "=== CDDAi Setup ==="

# 1. Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# 2. Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# 3. Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# 4. Install development dependencies
echo "Installing dev dependencies (pytest, black, mypy)..."
pip install pytest pytest-cov black mypy

# 5. Create config directory
echo "Creating config directory..."
mkdir -p ~/.cddai

# 6. Generate default config if not exists
if [ ! -f ~/.cddai/config.yaml ]; then
    echo "Generating default config..."
    python -m cddai.cli.config --generate-default
fi

# 7. Create data directories
echo "Creating data directories..."
mkdir -p data/knowledge_base/{mechanics,items,recipes,keybindings,guides}
mkdir -p logs

# 8. Verify CDDA installation
echo "Verifying CDDA installation..."
python -c "from cddai.cli.config import load_config; load_config()" || {
    echo "WARNING: CDDA path not configured. Edit ~/.cddai/config.yaml"
}

echo ""
echo "=== Setup Complete ==="
echo "Next steps:"
echo "  1. Edit ~/.cddai/config.yaml and set cdda_path"
echo "  2. Activate venv: source venv/bin/activate"
echo "  3. Run tests: pytest"
echo "  4. Try CLI: python -m cddai --help"
```

**Running Setup:**
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 9.2 Running CDDAi

**Command Structure (click-based CLI):**

```bash
# Activate virtual environment (if not already)
source venv/bin/activate

# Agent mode: Autonomous 3-day survival
cddai agent start --goal "survive 3 days"

# Agent mode with custom CDDA path (override config)
cddai agent start --goal "survive 3 days" --cdda-path /path/to/cdda

# Agent mode with debug logging
cddai agent start --goal "survive 3 days" --verbose

# Agent mode with quiet output (logs only)
cddai agent start --goal "survive 3 days" --quiet

# Show current configuration
cddai config show

# Validate configuration
cddai config validate

# Generate default config file
cddai config init
```

**Help System:**
```bash
# General help
cddai --help

# Agent command help
cddai agent --help
```

### 9.3 Configuration Management

**Config File Location:** `~/.cddai/config.yaml`

**First-Run Experience:**
1. User runs `cddai agent start` for first time
2. CLI detects missing config, runs `cddai config init`
3. Generates default config with placeholders
4. Prompts user: "Config created at ~/.cddai/config.yaml. Please edit cdda_path and run again."
5. User edits config, runs again
6. CLI validates config, starts session

**Configuration Validation:**
- Check cdda_path exists and is executable
- Check knowledge_base_path exists and has files
- Check log_dir is writable
- Validate YAML syntax

**Environment Variable Overrides:**
```bash
# Override CDDA path via env var
export CDDA_PATH=/Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles
cddai agent start --goal "survive 3 days"

# Set Claude API key (if needed in future)
export CLAUDE_API_KEY=sk-...
```

**CLI Argument Overrides (Highest Priority):**
```bash
# Override everything with CLI args
cddai agent start \
  --goal "survive 3 days" \
  --cdda-path /custom/path \
  --knowledge-base ./custom_knowledge \
  --log-dir ./custom_logs \
  --verbose
```

### 9.4 Logging and Observability

**Log Levels:**
- **DEBUG**: Verbose, all component interactions (use --verbose flag)
- **INFO**: Normal progress, turn-by-turn decisions (default)
- **WARNING**: Unexpected situations, retries
- **ERROR**: Failures, crashes

**Log Outputs:**

1. **Console (stdout):**
   - Turn-by-turn progress with reasoning
   - Errors and warnings
   - Controlled by --verbose/--quiet flags

2. **Decision Log (JSONL):**
   - Location: `logs/session_YYYYMMDD_HHMMSS.jsonl`
   - One JSON object per turn
   - Used for demo narration and debugging

3. **Application Log (Python logging):**
   - Location: `logs/app.log`
   - Standard Python logging format
   - All components log here

**Log Rotation:**
- For MVP: No rotation (manual cleanup)
- For V2: Rotate after 100MB or 30 days

**Monitoring (Manual for MVP):**
- Watch console output for errors
- Check `logs/app.log` for warnings
- Analyze decision logs after sessions

### 9.5 Session Management

**Starting a Session:**
```bash
cddai agent start --goal "survive 3 days"
```

**Session Lifecycle:**
1. Load configuration
2. Validate CDDA path and dependencies
3. Spawn CDDA process
4. Initialize knowledge base
5. Start decision loop (until goal or max_turns)
6. Log all decisions
7. On completion: Display summary (turns survived, goal status)
8. On failure: Log error, cleanup

**Graceful Shutdown (Ctrl+C):**
- Catch SIGINT signal
- Send quit commands to CDDA
- Flush logs
- Display session summary
- Exit cleanly

**Crash Recovery:**
- If CDDA crashes: TerminalController.restart()
- If Python crashes: Next run starts fresh (no resume for MVP)
- V2: Add checkpoint/resume from last saved turn

**Session Summary (End of Run):**
```
=== Session Complete ===
Goal: Survive 3 days
Status: SUCCESS
Turns: 287
Survival Time: 3 days, 2 hours
Decision Log: logs/session_20251012_143210.jsonl
Notable Events:
  - Day 1: Found water source
  - Day 2: Crafted stone knife
  - Day 3: Survived zombie encounter
```

### 9.6 Troubleshooting Common Issues

**Issue: "CDDA executable not found"**
- **Cause:** Invalid cdda_path in config
- **Fix:** Edit `~/.cddai/config.yaml`, set correct path, verify with `ls $CDDA_PATH`

**Issue: "Claude API timeout"**
- **Cause:** Network issue or API down
- **Fix:** Check internet connection, retry (automatic up to 3 times)

**Issue: "Knowledge file not found"**
- **Cause:** Missing knowledge base files
- **Fix:** Run `scripts/extract_knowledge.py` to populate data/knowledge_base/

**Issue: "Parsing failed, health is None"**
- **Cause:** CDDA screen format changed or unexpected state
- **Fix:** Enable debug mode (`--verbose`), save screen snapshot, update ScreenParser regex

**Issue: "Session stuck, no progress"**
- **Cause:** AI making same decision repeatedly (action doesn't achieve result)
- **Fix:** Check decision log, identify stuck pattern, improve knowledge or add loop detection

**Debug Mode (Detailed Logging):**
```bash
cddai agent start --goal "survive 3 days" --verbose --save-screenshots
```
- Saves ASCII screen captures to `logs/screenshots/`
- Logs every component call
- Useful for debugging parsing issues

### 9.7 DevOps Specialist Handoff (Optional for V2)

**For MVP:** Simple local execution is sufficient (no containerization, no CI/CD).

**For V2 (If Needed):** Engage devops-architecture specialist agent for:
- Docker containerization (portable development environment)
- CI/CD pipeline (GitHub Actions for testing on PRs)
- Cross-platform support (Linux, Windows beyond macOS)
- Deployment to cloud (if web interface V3 happens)
- Monitoring and alerting (Prometheus, Grafana for production)

**Trigger for Specialist:**
- Need to share with other developers (Docker for consistency)
- Ready for production deployment (V3 web interface)
- Want automated testing on every commit (CI/CD)

## 10. Security

### 10.1 Security Considerations for MVP

**Threat Model:**
- **Scope:** Local macOS development environment
- **Users:** Solo developer (Adrian)
- **Deployment:** No network exposure, no external users
- **Data Sensitivity:** Low (game logs, no personal data)

**Security Priorities for MVP:**
1. Protect API keys (Claude Code CLI credentials)
2. Prevent command injection via CDDA interaction
3. Basic file system security (logs, config)

**Out of Scope for MVP:**
- Authentication/authorization (single local user)
- Network security (no network services)
- Data encryption (low sensitivity data)
- Compliance (GDPR, HIPAA, etc.)

### 10.2 API Key Management

**Best Practice: Environment Variables for Secrets**

**Problem:** Hardcoding API keys in code or config files risks accidental git commits.

**Solution: Use environment variables**

```bash
# Set in shell profile (~/.zshrc or ~/.bashrc)
export CLAUDE_API_KEY=sk-ant-...

# Or set per-session
export CLAUDE_API_KEY=sk-ant-...
cddai agent start --goal "survive 3 days"
```

**Code Implementation:**
```python
import os

def get_claude_api_key() -> str:
    """Get Claude API key from environment."""
    api_key = os.environ.get("CLAUDE_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "CLAUDE_API_KEY not set. "
            "Set it in your shell: export CLAUDE_API_KEY=sk-ant-..."
        )
    return api_key
```

**Git Protection:**
```gitignore
# .gitignore
.env
*.key
config.yaml  # Don't commit user-specific config
```

### 10.3 Input Validation and Sanitization

**Risk: Command Injection via Terminal**

**Scenario:** Malicious input from CDDA terminal could execute unintended commands.

**Mitigation: Whitelist Keypresses**

```python
# Only allow valid CDDA keypresses
VALID_KEYS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 \n")

def send_keypress(key: str) -> None:
    """Send keypress with validation."""
    if key not in VALID_KEYS:
        raise ValueError(f"Invalid keypress: {key!r}. Only alphanumeric and space allowed.")
    self.process.send(key)
```

**Risk: Path Traversal in Config**

**Scenario:** Malicious config file with paths like `../../etc/passwd`.

**Mitigation: Resolve and Validate Paths**

```python
def load_cdda_path(path_str: str) -> Path:
    """Load CDDA path with validation."""
    path = Path(path_str).expanduser().resolve()

    # Ensure path exists
    if not path.exists():
        raise FileNotFoundError(f"CDDA path does not exist: {path}")

    # Ensure it's a file (not directory)
    if not path.is_file():
        raise ValueError(f"CDDA path is not a file: {path}")

    # Ensure it's executable
    if not os.access(path, os.X_OK):
        raise PermissionError(f"CDDA path is not executable: {path}")

    return path
```

### 10.4 File System Security

**Log Files:**
- Store in user-writable directory (`~/cddai/logs/`)
- Use restrictive permissions: 0600 (user read/write only)
- No sensitive data logged (game state only)

**Configuration File:**
- Store in user home directory (`~/.cddai/config.yaml`)
- Permissions: 0600 (user read/write only)
- Don't store API keys in config (use env vars)

**Knowledge Base:**
- Read-only access (no writes during runtime)
- Validate JSON before loading (catch corrupted files)

### 10.5 Dependency Security

**Dependency Scanning (V2):**
- For MVP: Manual review of requirements.txt
- For V2: Use `pip-audit` or `safety` to scan for vulnerabilities

**Requirements.txt (Pin Versions):**
```txt
# Pin exact versions for reproducibility and security
pexpect==4.9.0
click==8.1.7
PyYAML==6.0.1
pytest==7.4.3
black==23.12.1
mypy==1.7.1
```

**Update Strategy:**
- Review security advisories before updating
- Test thoroughly after updates
- Pin versions to prevent surprise breaks

### 10.6 CDDA Process Isolation

**Risk: CDDA Escape**

**Scenario:** CDDA could execute arbitrary commands if it has shell access.

**Mitigation: pexpect Isolation**
- pexpect spawns CDDA in controlled pseudoterminal
- CDDA has no shell access
- No CDDA mods or plugins loaded (vanilla game only)

**Resource Limits:**
- For MVP: No explicit limits (trust CDDA is well-behaved)
- For V2: Use `resource` module to limit CPU, memory if needed

### 10.7 Security Specialist Handoff (Optional for V2+)

**For MVP:** Basic security above is sufficient for local development.

**For V2+ (If Needed):** Engage security-architecture specialist agent for:
- Threat modeling for web interface (V3)
- Penetration testing
- Secrets management (HashiCorp Vault, AWS Secrets Manager)
- OWASP compliance
- Security audit and code review

**Trigger for Specialist:**
- Network-facing deployment (web interface V3)
- Multi-user support
- Processing sensitive user data
- Commercial product launch

---

## Specialist Sections

### Testing Specialist: Not Required for MVP

**Assessment:** Testing strategy in Section 8 is sufficient for MVP scope.

**Coverage:**
- Unit testing with pytest and fixtures
- Integration testing for layer interactions
- Minimal E2E testing (smoke tests only)
- Manual testing for demo runs (primary validation method)

**Rationale:**
- Small project (12 stories, 2-3 weeks)
- Solo developer with beginner skill level
- Portfolio demo (not production system requiring high test coverage)

**V2 Trigger:** Engage test-architect specialist if:
- Test suite exceeds 5 minutes runtime
- Complex edge cases discovered during demos
- Production deployment requires formal QA

---

### DevOps Specialist: Not Required for MVP

**Assessment:** Simple local execution is sufficient for MVP.

**Coverage:**
- Setup script for environment initialization
- CLI-based execution (no containers)
- Manual deployment (local macOS only)
- Basic logging and monitoring (console + log files)

**Rationale:**
- Local-only development (no servers, no containers)
- Solo developer (no team coordination needs)
- Portfolio demo (not production deployment)

**V2 Trigger:** Engage devops-architecture specialist if:
- Docker containerization needed (share with other developers)
- CI/CD pipeline desired (automated testing on commits)
- Cross-platform support (Linux, Windows beyond macOS)
- Production deployment (V3 web interface)

---

### Security Specialist: Not Required for MVP

**Assessment:** Basic security practices in Section 10 are sufficient.

**Coverage:**
- API key management via environment variables
- Input validation (keypress whitelisting, path validation)
- File system permissions (restrictive on logs and config)
- Dependency pinning (specific versions in requirements.txt)

**Rationale:**
- Low threat surface (local execution, no network exposure)
- No sensitive data (game logs only)
- Solo developer (no multi-user concerns)
- Non-commercial demo (no compliance requirements)

**V2 Trigger:** Engage security-architecture specialist if:
- Web interface deployment (V3) - introduces network attack surface
- Multi-user support - requires authentication/authorization
- Processing sensitive data - requires encryption, compliance
- Commercial product - requires security audit, penetration testing

---

_Generated using BMad Method Solution Architecture workflow_
_Project: CDDAi - AI-Powered Autonomous Gameplay Agent for CDDA_
_Date: 2025-10-12_
_Author: Adrian_
