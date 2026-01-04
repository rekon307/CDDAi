# Tech Spec: Epic 2 - Agent Intelligence (Knowledge and Decision-Making)

**Project:** CDDAi
**Date:** 2025-10-12
**Epic:** Epic 2 - Agent Intelligence
**Author:** Adrian
**Based on:** solution-architecture.md v1.0

---

## Epic Overview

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

**Estimated Stories:** 4-6

---

## Table of Contents

1. [Technology Stack](#1-technology-stack)
2. [Component Architecture](#2-component-architecture)
3. [Data Models](#3-data-models)
4. [Implementation Details](#4-implementation-details)
5. [Testing Strategy](#5-testing-strategy)
6. [Implementation Roadmap](#6-implementation-roadmap)

---

## 1. Technology Stack

### Core Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Runtime environment |
| Claude Code CLI | latest | AI decision-making (~200K token context) |
| json | stdlib | Knowledge file parsing |
| pathlib | stdlib | File system operations |
| subprocess | stdlib | Call Claude Code CLI |
| PyYAML | 6.0.1 | Config file parsing |
| click | 8.1.7 | CLI framework |

### Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| pytest | 7.4.3 | Testing framework |
| mypy | 1.7.1 | Type checking |
| black | 23.12.1 | Code formatting |

---

## 2. Component Architecture

### 2.1 Layer Overview

Epic 2 implements **Layers 3, 4, 5** plus **Cross-Cutting Concerns**:

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 5: CLI Interface                                      │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ CLICommands (click-based)                              │ │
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

Cross-Cutting: DecisionLogger (all layers use it)
```

### 2.2 Component Responsibilities

**Layer 3: Knowledge**
- **KnowledgeBase**: Load and cache knowledge files (JSON + markdown)
- **ContextAnalyzer**: Determine what knowledge is relevant based on GameState

**Layer 4: Decision**
- **DecisionEngine**: Orchestrate main decision loop, coordinate all layers
- **AIInterface**: Build prompts, query Claude Code CLI, parse responses
- **GoalManager**: Track high-level goals, check completion

**Layer 5: CLI**
- **CLICommands**: click-based command structure (`cddai agent start`)

**Cross-Cutting:**
- **DecisionLogger**: Log all decisions in JSONL format

---

## 3. Data Models

### 3.1 Knowledge File Formats

**Mechanics Knowledge (JSON):**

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

**Survival Guide (Markdown):**

```markdown
# Early Survival Guide (Days 1-3)

## Day 1 Priorities

1. **Immediate Needs (First Hour)**
   - Find clean water source (thirst kills fastest)
   - Secure shelter with door (zombies can't open doors)
   - Find backpack for carrying capacity

2. **Resource Gathering (Hours 2-4)**
   - Examine all containers (e, then direction)
   - Collect: water bottles, food, blankets, basic tools
   - Avoid combat (no weapons yet)

## Keybindings

- `e` + direction: Examine nearby tiles
- `E`: Drink from source
- `G`: Pick up item
...
```

**Keybindings Database (JSON):**

```json
{
  "keybindings": [
    {"key": "e", "action": "Examine nearby tile", "context": "general"},
    {"key": "E", "action": "Drink from water source", "context": "near_water"},
    {"key": "G", "action": "Pick up item", "context": "near_item"},
    {"key": "a", "action": "Activate item", "context": "with_item"},
    {"key": "&", "action": "Craft", "context": "crafting_menu"}
  ]
}
```

---

### 3.2 Decision Log Format (JSONL)

```json
{
  "turn": 45,
  "timestamp": "2025-10-12T14:32:10.123Z",
  "game_time_minutes": 90,
  "state_snapshot": {
    "health": 95,
    "thirst": "Thirsty",
    "hunger": "Full",
    "location": "Shelter",
    "visible_items": ["water bottle"],
    "visible_threats": []
  },
  "context_tags": ["thirst_mechanics", "water_sources"],
  "knowledge_loaded": "THIRST SYSTEM: Thirst increases every 30 minutes...",
  "ai_prompt": "GOAL: Survive 3 days\n\nSTATE: Health 95, Thirst: Thirsty...",
  "ai_reasoning": "Player is thirsty. Last water 90 minutes ago. Should find water soon before Very Thirsty penalty. Nearby items include water bottle.",
  "action_taken": "e",
  "action_description": "Examine nearby items to find water bottle",
  "execution_time_ms": 3421,
  "goal_progress": "Day 1.25 / 3.0 (41% complete)"
}
```

---

## 4. Implementation Details

### 4.1 Component: KnowledgeBase

**File:** `src/cddai/knowledge/knowledge_base.py`

**Purpose:** Load and cache game knowledge from files

**Class Definition:**

```python
import json
import logging
from pathlib import Path
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class KnowledgeBase:
    """Storage and retrieval for CDDA game knowledge."""

    def __init__(self, knowledge_path: Path):
        """
        Initialize with path to knowledge base directory.

        Args:
            knowledge_path: Path to data/knowledge_base/
        """
        self.knowledge_path = knowledge_path
        self.cache: Dict[str, str] = {}  # Cache formatted knowledge by tag combo

    def load_knowledge(self, tags: List[str]) -> str:
        """
        Load all knowledge files matching given tags.

        Implementation:
            1. For each tag, find matching files
            2. Load file contents (JSON or markdown)
            3. Format for Claude prompt
            4. Combine and return

        Args:
            tags: Context tags like ["thirst_mechanics", "water_sources"]

        Returns:
            Combined text from all matching files, formatted for Claude

        Example output:
            "THIRST SYSTEM: Thirst increases every 30 minutes...
             WATER SOURCES: Clean water, toilet water, river water..."

        Caching:
            Cache by tag combination for performance
        """
        cache_key = "|".join(sorted(tags))
        if cache_key in self.cache:
            logger.debug(f"Knowledge cache hit: {cache_key}")
            return self.cache[cache_key]

        logger.debug(f"Loading knowledge for tags: {tags}")

        knowledge_parts = []

        # Always include baseline knowledge
        baseline = self._load_baseline_knowledge()
        knowledge_parts.append(baseline)

        # Load tag-specific knowledge
        for tag in tags:
            content = self._load_knowledge_for_tag(tag)
            if content:
                knowledge_parts.append(content)

        # Combine
        combined = "\n\n".join(knowledge_parts)

        # Cache
        self.cache[cache_key] = combined

        logger.debug(f"Loaded knowledge: {len(combined)} characters")
        return combined

    def _load_baseline_knowledge(self) -> str:
        """
        Load always-included baseline knowledge.

        Files:
            - keybindings/cdda_controls.json (how to perform actions)
            - guides/basic_survival.md (core mechanics)
        """
        baseline_parts = []

        # Load keybindings
        keybindings_file = self.knowledge_path / "keybindings" / "cdda_controls.json"
        if keybindings_file.exists():
            with open(keybindings_file, 'r') as f:
                data = json.load(f)
            # Format as readable text
            formatted = "KEYBINDINGS:\n"
            for kb in data.get("keybindings", []):
                formatted += f"  {kb['key']}: {kb['action']}\n"
            baseline_parts.append(formatted)

        # Load basic survival guide
        survival_file = self.knowledge_path / "guides" / "basic_survival.md"
        if survival_file.exists():
            content = survival_file.read_text()
            baseline_parts.append(f"BASIC SURVIVAL:\n{content}")

        return "\n\n".join(baseline_parts)

    def _load_knowledge_for_tag(self, tag: str) -> str:
        """
        Load knowledge files matching a specific tag.

        Implementation:
            Search all knowledge files, load those with matching tag

        Args:
            tag: Single tag (e.g., "thirst_mechanics")

        Returns:
            Formatted knowledge text
        """
        knowledge_parts = []

        # Map tags to file locations
        tag_to_files = {
            "thirst_mechanics": ["mechanics/thirst_system.json"],
            "hunger_mechanics": ["mechanics/hunger_system.json"],
            "water_sources": ["items/water_sources.json"],
            "food_sources": ["items/food_items.json"],
            "crafting": ["recipes/early_game_crafting.json"],
            "combat_tactics": ["guides/combat_tactics.md"]
        }

        file_paths = tag_to_files.get(tag, [])
        for file_rel_path in file_paths:
            file_path = self.knowledge_path / file_rel_path
            if not file_path.exists():
                logger.warning(f"Knowledge file not found: {file_path}")
                continue

            # Load based on file type
            if file_path.suffix == ".json":
                with open(file_path, 'r') as f:
                    data = json.load(f)
                # Format JSON as readable text
                formatted = self._format_json_knowledge(data)
                knowledge_parts.append(formatted)
            elif file_path.suffix == ".md":
                content = file_path.read_text()
                knowledge_parts.append(content)

        return "\n\n".join(knowledge_parts)

    def _format_json_knowledge(self, data: Dict[str, Any]) -> str:
        """
        Format JSON knowledge file as readable text for Claude.

        Args:
            data: Parsed JSON data

        Returns:
            Formatted string
        """
        topic = data.get("topic", "Unknown")
        summary = data.get("summary", "")
        details = data.get("details", {})

        formatted = f"{topic.upper()}:\n{summary}\n"

        # Format details (structure varies per file)
        for key, value in details.items():
            formatted += f"\n{key.replace('_', ' ').title()}:\n"
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        formatted += f"  - {', '.join(f'{k}: {v}' for k, v in item.items())}\n"
                    else:
                        formatted += f"  - {item}\n"
            else:
                formatted += f"  {value}\n"

        return formatted

    def get_keybinding(self, action: str) -> str:
        """
        Look up keyboard key for an action.

        Args:
            action: Action name (e.g., "examine")

        Returns:
            Key string (e.g., "e")
        """
        keybindings_file = self.knowledge_path / "keybindings" / "cdda_controls.json"
        if not keybindings_file.exists():
            logger.warning("Keybindings file not found")
            return ""

        with open(keybindings_file, 'r') as f:
            data = json.load(f)

        for kb in data.get("keybindings", []):
            if action.lower() in kb["action"].lower():
                return kb["key"]

        logger.warning(f"Keybinding not found for action: {action}")
        return ""
```

**Key Implementation Notes:**
- **Baseline knowledge**: Always include keybindings + basic survival (every prompt)
- **Tag mapping**: Manually map tags to file paths (simple for MVP, can enhance later)
- **Caching**: Cache formatted knowledge by tag combination (avoid re-reading files)
- **JSON formatting**: Convert JSON to readable text for Claude (not raw JSON)

---

### 4.2 Component: ContextAnalyzer

**File:** `src/cddai/knowledge/context_analyzer.py`

**Purpose:** Determine what knowledge is relevant for current game state

**Class Definition:**

```python
import logging
from typing import List, Dict
from ..models.game_state import GameState

logger = logging.getLogger(__name__)

class ContextAnalyzer:
    """Determines what knowledge is relevant for current situation."""

    def analyze_situation(self, state: GameState) -> List[str]:
        """
        Analyze game state and return relevant knowledge tags.

        Logic:
        - CRITICAL (always include if triggered):
          * Health < 30 → ["combat_tactics", "healing"]
          * Thirst "Dehydrated" → ["thirst_mechanics", "water_sources"]
          * Hunger "Starving" → ["hunger_mechanics", "food_sources"]

        - IMPORTANT (include if space):
          * Thirst "Very Thirsty" → ["thirst_mechanics"]
          * Hunger "Very Hungry" → ["hunger_mechanics"]
          * Threats visible → ["combat_tactics"]

        - USEFUL (include if space):
          * Near items → ["item_identification"]
          * Near crafting → ["crafting"]

        Args:
            state: Current GameState

        Returns:
            List of tags ordered by priority (most urgent first)
        """
        logger.debug("Analyzing situation for knowledge selection")

        tags = []
        urgency_scores = self._assess_urgency(state)

        # Add tags by urgency priority
        for tag, urgency in sorted(urgency_scores.items(), key=lambda x: x[1], reverse=True):
            if urgency >= 8:  # CRITICAL
                tags.append(tag)
            elif urgency >= 5 and len(tags) < 5:  # IMPORTANT
                tags.append(tag)
            elif urgency >= 2 and len(tags) < 8:  # USEFUL
                tags.append(tag)

        # Remove duplicates, preserve order
        seen = set()
        unique_tags = []
        for tag in tags:
            if tag not in seen:
                seen.add(tag)
                unique_tags.append(tag)

        logger.debug(f"Selected tags: {unique_tags}")
        return unique_tags

    def _assess_urgency(self, state: GameState) -> Dict[str, int]:
        """
        Calculate urgency scores for different needs.

        Returns:
            Dict of tag → urgency score (0-10, higher = more urgent)
        """
        urgency = {}

        # Health
        if state.health is not None:
            if state.health < 30:
                urgency["combat_tactics"] = 10  # CRITICAL
                urgency["healing"] = 10
            elif state.health < 60:
                urgency["healing"] = 5  # IMPORTANT

        # Thirst
        if state.thirst == "Dehydrated":
            urgency["thirst_mechanics"] = 10  # CRITICAL
            urgency["water_sources"] = 10
        elif state.thirst == "Very Thirsty":
            urgency["thirst_mechanics"] = 7  # IMPORTANT
            urgency["water_sources"] = 7
        elif state.thirst == "Thirsty":
            urgency["thirst_mechanics"] = 4  # USEFUL

        # Hunger
        if state.hunger == "Starving":
            urgency["hunger_mechanics"] = 10  # CRITICAL
            urgency["food_sources"] = 10
        elif state.hunger == "Very Hungry":
            urgency["hunger_mechanics"] = 6  # IMPORTANT
            urgency["food_sources"] = 6
        elif state.hunger == "Hungry":
            urgency["food_sources"] = 3  # USEFUL

        # Threats
        if state.visible_threats:
            urgency["combat_tactics"] = 9  # CRITICAL (imminent danger)

        # Items nearby
        if state.visible_items:
            urgency["item_identification"] = 3  # USEFUL

        # Time-based (later in game, crafting becomes relevant)
        if state.world_time > 480:  # After day 1
            urgency["crafting"] = 2  # USEFUL

        return urgency
```

**Key Implementation Notes:**
- **Priority levels**: CRITICAL (8-10), IMPORTANT (5-7), USEFUL (2-4)
- **Token budget**: Limit to ~8 tags max (each tag = ~2-5K tokens)
- **Urgency scoring**: Transparent calculation for debugging
- **Extensible**: Easy to add new tags and urgency rules

---

### 4.3 Component: AIInterface

**File:** `src/cddai/decision/ai_interface.py`

**Purpose:** Interface with Claude Code CLI for AI decisions

**Class Definition:**

```python
import subprocess
import json
import logging
from typing import Dict
from ..models.game_state import GameState

logger = logging.getLogger(__name__)

class AIInterface:
    """Communicates with Claude Code CLI for AI decisions."""

    def __init__(self, timeout_seconds: int = 30, max_retries: int = 3):
        """
        Initialize AI interface.

        Args:
            timeout_seconds: Timeout for Claude API calls
            max_retries: Number of retries on failure
        """
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    # Decision Modes:
    # The AIInterface supports three decision input modes:
    #
    # 1. API Mode (default): Calls Claude Code CLI via subprocess
    #    - Use case: Production autonomous agent
    #    - Cost: Claude API tokens ($20-50 for extended test runs)
    #
    # 2. Guided Mode: Interactive console input
    #    - Use case: Development/debugging
    #    - Enable: Pass guided_mode=True to __init__()
    #    - Implementation: _call_claude_interactive() prompts user for JSON decisions
    #
    # 3. File-Based Mode: Communication via /tmp files (added in Story 2.6)
    #    - Use case: Leverage Claude Code subscription for testing (zero API cost)
    #    - Enable: Pass file_based_mode=True to __init__()
    #    - Implementation: _call_claude_file_based() writes prompt to /tmp/cdda_prompt.txt,
    #                      reads decision from /tmp/cdda_decision.json
    #    - Timeout: 300 seconds (allows human Claude Code operator to analyze and respond)
    #    - Benefits: Zero API costs, strategic AI decisions, works within Bash tool capabilities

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

        Raises:
            RuntimeError: If Claude API fails after retries
        """
        logger.debug("Querying Claude for decision")

        prompt = self._build_prompt(state, knowledge, goal)

        # Retry logic
        for attempt in range(self.max_retries):
            try:
                response = self._call_claude_cli(prompt)
                parsed = self._parse_response(response)
                logger.debug(f"Claude decision: {parsed['action']}")
                return parsed
            except Exception as e:
                logger.warning(f"Claude query failed (attempt {attempt+1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise RuntimeError(f"Claude API failed after {self.max_retries} retries")
                time.sleep(2 ** attempt)  # Exponential backoff

    def _build_prompt(self, state: GameState, knowledge: str, goal: str) -> str:
        """
        Construct prompt for Claude.

        Format:
        ---
        GOAL: {goal}

        CURRENT STATE:
        - Turn: {turn}
        - Health: {health}
        - Thirst: {thirst}
        - Hunger: {hunger}
        - Location: {location}
        - Nearby Items: {items}
        - Threats: {threats}

        KNOWLEDGE:
        {knowledge}

        INSTRUCTION:
        You are playing CDDA. Based on the state and knowledge, what single keypress should you make next?
        Respond in JSON: {"action": "key", "reasoning": "explanation"}
        ---

        Returns:
            Formatted prompt string
        """
        prompt = f"""GOAL: {goal}

CURRENT STATE:
- Turn: {state.turn_number}
- Health: {state.health}
- Thirst: {state.thirst}
- Hunger: {state.hunger}
- Fatigue: {state.fatigue}
- Morale: {state.morale}
- Location: {state.location}
- Nearby Items: {', '.join(state.visible_items) if state.visible_items else 'None'}
- Threats: {', '.join(state.visible_threats) if state.visible_threats else 'None'}
- World Time: {state.world_time} minutes ({state.world_time / 1440:.1f} days)

KNOWLEDGE:
{knowledge}

INSTRUCTION:
You are playing CDDA (Cataclysm: Dark Days Ahead), a turn-based survival roguelike.
Based on the current state and knowledge provided, decide the single keypress to make next.

Respond ONLY in JSON format:
{{"action": "single_key", "reasoning": "brief explanation"}}

Example responses:
{{"action": "e", "reasoning": "Examine nearby to find water source"}}
{{"action": "G", "reasoning": "Pick up the water bottle to avoid dehydration"}}

Your response:"""

        logger.debug(f"Built prompt: {len(prompt)} characters")
        return prompt

    def _call_claude_cli(self, prompt: str) -> str:
        """
        Execute Claude Code CLI as subprocess.

        Implementation:
            subprocess.run(["claude-code", prompt], capture_output=True, text=True)

        Returns:
            Claude's response text

        Raises:
            subprocess.TimeoutExpired: If timeout
            subprocess.CalledProcessError: If CLI fails
        """
        logger.debug("Calling Claude Code CLI")

        result = subprocess.run(
            ["claude", "code", prompt],  # Assuming "claude code" is the CLI command
            capture_output=True,
            text=True,
            timeout=self.timeout_seconds
        )

        if result.returncode != 0:
            raise subprocess.CalledProcessError(result.returncode, result.args, result.stderr)

        return result.stdout

    def _parse_response(self, response: str) -> Dict[str, str]:
        """
        Parse Claude's JSON response.

        Expected format:
            {"action": "e", "reasoning": "..."}

        Returns:
            Parsed dict

        Raises:
            ValueError: If response is not valid JSON or missing required fields
        """
        try:
            # Claude may return markdown code blocks, extract JSON
            if "```json" in response:
                # Extract content between ```json and ```
                start = response.find("```json") + 7
                end = response.find("```", start)
                response = response[start:end].strip()

            data = json.loads(response)

            if "action" not in data:
                raise ValueError("Response missing 'action' field")

            return {
                "action": data["action"],
                "reasoning": data.get("reasoning", "No reasoning provided")
            }

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {response}")
            raise ValueError(f"Failed to parse Claude response: {e}")
```

**Key Implementation Notes:**
- **Structured prompt**: Clear sections (GOAL, STATE, KNOWLEDGE, INSTRUCTION)
- **JSON response**: Request JSON for reliable parsing
- **Error handling**: Retry with exponential backoff on timeout
- **Response parsing**: Handle markdown code blocks (Claude often wraps JSON in ```)

---

### 4.4 Component: DecisionEngine

**File:** `src/cddai/decision/decision_engine.py`

**Purpose:** Orchestrate the autonomous decision loop

**Class Definition:**

```python
import logging
from typing import Optional
from ..execution.terminal_controller import TerminalController
from ..perception.state_composer import StateComposer
from ..perception.screen_capture import ScreenCapture
from ..perception.screen_parser import ScreenParser
from ..perception.json_reader import JSONReader
from ..knowledge.knowledge_base import KnowledgeBase
from ..knowledge.context_analyzer import ContextAnalyzer
from .ai_interface import AIInterface
from .goal_manager import GoalManager
from ..logging.decision_logger import DecisionLogger
from ..models.game_state import GameState

logger = logging.getLogger(__name__)

class DecisionEngine:
    """Orchestrates the autonomous decision loop."""

    def __init__(
        self,
        terminal: TerminalController,
        screen_capture: ScreenCapture,
        screen_parser: ScreenParser,
        json_reader: JSONReader,
        state_composer: StateComposer,
        knowledge_base: KnowledgeBase,
        context_analyzer: ContextAnalyzer,
        ai_interface: AIInterface,
        goal_manager: GoalManager,
        decision_logger: DecisionLogger
    ):
        """Initialize with all dependencies (dependency injection)."""
        self.terminal = terminal
        self.screen_capture = screen_capture
        self.screen_parser = screen_parser
        self.json_reader = json_reader
        self.state_composer = state_composer
        self.knowledge_base = knowledge_base
        self.context_analyzer = context_analyzer
        self.ai_interface = ai_interface
        self.goal_manager = goal_manager
        self.decision_logger = decision_logger

        self.turn = 0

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

        Args:
            goal: High-level objective (e.g., "survive 3 days")
            max_turns: Maximum turns before stopping
        """
        logger.info(f"Starting session: goal='{goal}', max_turns={max_turns}")
        self.decision_logger.start_session()
        self.goal_manager.set_goal(goal)

        try:
            while self.turn < max_turns:
                # Check goal completion
                state = self.get_current_state()

                if self.goal_manager.is_complete(state):
                    logger.info(f"Goal achieved in {self.turn} turns!")
                    break

                # Make decision
                context_tags = self.context_analyzer.analyze_situation(state)
                knowledge = self.knowledge_base.load_knowledge(context_tags)
                decision = self.ai_interface.query_claude(state, knowledge, goal)

                # Execute action
                self.execute_action(decision["action"])

                # Log decision
                self.decision_logger.log_decision(
                    turn=self.turn,
                    state=state,
                    context_tags=context_tags,
                    reasoning=decision["reasoning"],
                    action=decision["action"],
                    execution_time_ms=0  # TODO: measure actual time
                )

                # Display progress
                self._display_progress(state, decision)

                self.turn += 1

        except KeyboardInterrupt:
            logger.info("Session interrupted by user (Ctrl+C)")
        except Exception as e:
            logger.error(f"Session failed: {e}", exc_info=True)
            raise
        finally:
            logger.info(f"Session ended after {self.turn} turns")
            self._display_summary(state)

    def get_current_state(self) -> GameState:
        """
        Get unified game state from perception layer.

        Calls: ScreenCapture → ScreenParser → JSONReader → StateComposer

        Returns:
            Current GameState
        """
        # Capture screen
        screen_text = self.screen_capture.capture_screen()
        clean_text = self.screen_capture.strip_ansi_codes(screen_text)

        # Parse ASCII
        ascii_data = self.screen_parser.parse_state(clean_text)

        # Read JSON
        json_data = self.json_reader.read_save_file()

        # Compose
        state = self.state_composer.compose_state(ascii_data, json_data, self.turn)

        return state

    def execute_action(self, action: str) -> None:
        """Send keypress to game via TerminalController."""
        logger.debug(f"Executing action: {action}")
        self.terminal.send_keypress(action)

    def _display_progress(self, state: GameState, decision: Dict[str, str]) -> None:
        """
        Display real-time progress to stdout.

        Format:
        [Turn 045] [14:32:10] [Action: e] Examining nearby items to find water
          ├─ Reasoning: Player thirsty (90min since last water), bottle visible
          ├─ State: Health 95 | Thirst: Thirsty | Location: Shelter
          └─ Progress: Day 1.25 / 3.0 (41% complete)
        """
        timestamp = state.timestamp.strftime("%H:%M:%S")
        progress = self.goal_manager.get_progress(state)

        print(f"\n[Turn {state.turn_number:03d}] [{timestamp}] [Action: {decision['action']}] {decision['reasoning']}")
        print(f"  ├─ State: Health {state.health} | Thirst: {state.thirst} | Hunger: {state.hunger} | Location: {state.location}")
        print(f"  └─ Progress: {progress}")

    def _display_summary(self, final_state: GameState) -> None:
        """Display session summary at end."""
        print("\n" + "="*60)
        print("SESSION SUMMARY")
        print("="*60)
        print(f"Turns: {self.turn}")
        print(f"Final State: Health {final_state.health}, Day {final_state.world_time / 1440:.1f}")
        print(f"Goal Status: {'ACHIEVED' if self.goal_manager.is_complete(final_state) else 'NOT ACHIEVED'}")
        print(f"Log File: {self.decision_logger.current_session_file}")
        print("="*60)
```

**Key Implementation Notes:**
- **Main loop**: Clear turn-based structure (get state → decide → execute → log)
- **Dependency injection**: All components injected for testability
- **Real-time display**: Show progress each turn (beginner-friendly observability)
- **Error handling**: Graceful Ctrl+C handling, cleanup in finally block

---

### 4.5 Component: GoalManager

**File:** `src/cddai/decision/goal_manager.py`

**Purpose:** Track and check goal completion

**Class Definition:**

```python
import logging
from ..models.game_state import GameState

logger = logging.getLogger(__name__)

class GoalManager:
    """Tracks progress toward high-level goals."""

    def __init__(self):
        self.goal: str = ""
        self.start_time: int = 0  # World time at goal start

    def set_goal(self, goal_description: str) -> None:
        """Set the current goal."""
        self.goal = goal_description.lower()
        logger.info(f"Goal set: {goal_description}")

    def is_complete(self, state: GameState) -> bool:
        """
        Check if goal has been achieved.

        Implementation:
            Simple string matching for MVP

        Args:
            state: Current GameState

        Returns:
            True if goal achieved
        """
        # Initialize start time on first check
        if self.start_time == 0:
            self.start_time = state.world_time

        # Parse goal
        if "survive 3 days" in self.goal:
            elapsed_time = state.world_time - self.start_time
            target_time = 3 * 24 * 60  # 3 days in minutes = 4320
            return elapsed_time >= target_time

        elif "find vehicle" in self.goal:
            return any("vehicle" in item.lower() for item in state.visible_items)

        else:
            logger.warning(f"Unknown goal: {self.goal}")
            return False

    def get_progress(self, state: GameState) -> str:
        """
        Return human-readable progress.

        Returns:
            Progress string (e.g., "Day 1.5 / 3.0 (50% complete)")
        """
        if "survive 3 days" in self.goal:
            elapsed_time = state.world_time - self.start_time
            days_elapsed = elapsed_time / (24 * 60)
            target_days = 3.0
            percent = min(100, (days_elapsed / target_days) * 100)
            return f"Day {days_elapsed:.1f} / {target_days} ({percent:.0f}% complete)"

        return "Progress tracking not implemented for this goal"
```

**Key Implementation Notes:**
- **Simple MVP implementation**: String matching for goals
- **Extensible**: V2 can add complex multi-stage goals
- **Progress reporting**: Human-readable for console output

---

### 4.6 Component: DecisionLogger

**File:** `src/cddai/logging/decision_logger.py`

**Purpose:** Log all decisions in JSONL format

**Class Definition:**

```python
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from ..models.game_state import GameState

logger = logging.getLogger(__name__)

class DecisionLogger:
    """Logs all decisions and state changes."""

    def __init__(self, log_dir: Path):
        """
        Initialize logger.

        Args:
            log_dir: Directory for log files (e.g., logs/)
        """
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_session_file: Optional[Path] = None

    def start_session(self) -> None:
        """
        Create new log file for this session.

        Filename: session_YYYYMMDD_HHMMSS.jsonl
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_session_file = self.log_dir / f"session_{timestamp}.jsonl"
        logger.info(f"Started logging to {self.current_session_file}")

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

        Args:
            turn: Turn number
            state: Current GameState
            context_tags: Tags used for knowledge selection
            reasoning: AI's reasoning for action
            action: Keypress executed
            execution_time_ms: Time taken for decision
        """
        if not self.current_session_file:
            logger.error("No session started, cannot log decision")
            return

        log_entry = {
            "turn": turn,
            "timestamp": datetime.now().isoformat(),
            "game_time_minutes": state.world_time,
            "state_snapshot": {
                "health": state.health,
                "thirst": state.thirst,
                "hunger": state.hunger,
                "location": state.location,
                "visible_items": state.visible_items,
                "visible_threats": state.visible_threats
            },
            "context_tags": context_tags,
            "ai_reasoning": reasoning,
            "action_taken": action,
            "execution_time_ms": execution_time_ms
        }

        # Append to JSONL file
        with open(self.current_session_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

    def log_error(self, error_type: str, message: str) -> None:
        """Log errors and warnings."""
        logger.error(f"{error_type}: {message}")
        # Could also write to separate error log if needed
```

**Key Implementation Notes:**
- **JSONL format**: One JSON object per line (streamable, crash-safe)
- **Append-only**: Each write is atomic, no risk of corruption
- **Human-readable**: JSON with formatting, easy to parse for analysis

---

## 5. Testing Strategy

### 5.1 Unit Testing

**Test Files:**
- `tests/unit/test_knowledge_base.py`
- `tests/unit/test_context_analyzer.py`
- `tests/unit/test_ai_interface.py`
- `tests/unit/test_decision_engine.py`
- `tests/unit/test_goal_manager.py`

**Approach:**
- Mock file I/O for KnowledgeBase
- Use fixture GameState for ContextAnalyzer
- Mock subprocess for AIInterface
- Mock all dependencies for DecisionEngine

**Example Test (ContextAnalyzer):**

```python
# tests/unit/test_context_analyzer.py
import pytest
from cddai.knowledge.context_analyzer import ContextAnalyzer
from cddai.models.game_state import GameState
from datetime import datetime

def test_critical_thirst_tags():
    """Test that dehydration triggers critical tags."""
    state = GameState(
        health=100,
        thirst="Dehydrated",
        hunger="Full",
        fatigue="Fresh",
        morale=0,
        location="Shelter",
        visible_items=[],
        visible_threats=[],
        inventory=[],
        skills={},
        world_time=100,
        turn_number=10,
        timestamp=datetime.now(),
        consistency_score=1.0
    )

    analyzer = ContextAnalyzer()
    tags = analyzer.analyze_situation(state)

    # Critical thirst should be top priority
    assert "thirst_mechanics" in tags
    assert "water_sources" in tags
    assert tags.index("thirst_mechanics") < 3  # High priority

def test_no_urgency_baseline_tags():
    """Test that healthy state includes only baseline tags."""
    state = GameState(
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
        world_time=100,
        turn_number=10,
        timestamp=datetime.now(),
        consistency_score=1.0
    )

    analyzer = ContextAnalyzer()
    tags = analyzer.analyze_situation(state)

    # No urgent needs, should return minimal tags
    assert len(tags) <= 3
```

---

### 5.2 Integration Testing

**Approach:**
- Mock AIInterface (return fixture responses)
- Use real components for other layers
- Run 10-turn session, verify orchestration

**Example Integration Test:**

```python
# tests/integration/test_decision_loop.py
import pytest
from unittest.mock import Mock
from cddai.decision.decision_engine import DecisionEngine
# ... import other components

def test_decision_loop_10_turns():
    """Test 10-turn decision loop with mocked AI."""
    # Setup
    mock_ai = Mock()
    mock_ai.query_claude.return_value = {
        "action": "e",
        "reasoning": "Examine nearby items"
    }

    # Initialize engine with mocked AI
    engine = DecisionEngine(
        terminal=Mock(),
        screen_capture=Mock(),
        screen_parser=Mock(),
        json_reader=Mock(),
        state_composer=Mock(),
        knowledge_base=Mock(),
        context_analyzer=Mock(),
        ai_interface=mock_ai,
        goal_manager=Mock(),
        decision_logger=Mock()
    )

    # Run 10 turns
    engine.run_session(goal="test goal", max_turns=10)

    # Verify
    assert mock_ai.query_claude.call_count == 10
    # More assertions on component interactions
```

---

## 6. Implementation Roadmap

### Phase 3: Intelligence (Days 7-10)

**Day 7:**
1. Create knowledge base directory structure
2. Create sample knowledge files (thirst_system.json, early_survival_guide.md)
3. Implement KnowledgeBase (load_knowledge, caching)

**Day 8:**
4. Implement ContextAnalyzer (analyze_situation, urgency scoring)
5. Unit tests for knowledge layer

**Day 9:**
6. Implement AIInterface (query_claude, prompt building)
7. Test Claude integration (manual test with real API)

**Day 10:**
8. Implement GoalManager (basic "survive 3 days" goal)
9. Implement DecisionLogger (JSONL writing)

---

### Phase 4: Agent Loop (Days 11-14)

**Day 11:**
10. Implement DecisionEngine (main run_session loop)
11. Wire up all dependencies

**Day 12:**
12. Integration test: Run 10-turn session with mocked AI
13. Debug orchestration issues

**Day 13:**
14. End-to-end test: Run 50-turn session with real Claude
15. Observe AI behavior, improve knowledge files

**Day 14:**
16. Implement CLI commands (click-based interface)
17. Test full stack: `cddai agent start --goal "survive 3 days"`

---

### Phase 5: Demo Runs (Days 15-21)

**Days 15-17:**
18. Multiple 3-day survival attempts (aim for 80% success rate)
19. Refine knowledge files based on failures
20. Improve prompt engineering

**Days 18-19:**
21. Record successful 3-day run
22. Generate narration script from decision logs

**Days 20-21:**
23. Video editing and demo polish
24. Portfolio integration

---

## Acceptance Criteria

Epic 2 is complete when:

1. ✅ **KnowledgeBase** loads all knowledge files, caches efficiently
2. ✅ **ContextAnalyzer** selects appropriate tags based on urgency
3. ✅ **AIInterface** successfully queries Claude and parses responses
4. ✅ **DecisionEngine** runs autonomous session for 50+ turns without crashes
5. ✅ **GoalManager** correctly detects "survive 3 days" goal completion
6. ✅ **DecisionLogger** creates JSONL logs with all required fields
7. ✅ Integration test: 50-turn session with mocked AI completes successfully
8. ✅ E2E test: 3-day survival achieved in 80%+ of attempts (5 runs)
9. ✅ CLI: `cddai agent start --goal "survive 3 days"` works end-to-end

---

## Dependencies and Constraints

**Dependencies:**
- Epic 1 (Core Infrastructure) must be complete
- Claude Code CLI access required

**Constraints:**
- Claude API latency: <5s per decision (NFR002)
- Knowledge files: Manual curation required (no automated extraction for MVP)
- Goal types: Limited to simple string-based goals for MVP

---

**Document Version:** 1.0
**Status:** Ready for Implementation
**Next:** Begin Phase 3, Day 7 (Knowledge Base Setup)

---

## Post-Review Follow-ups

**From Story 2.5 Review (2025-10-12)**:
- **[Low Priority]** Run black formatter on decision_engine.py (Story 2.5, Finding L1)
- **[Low Priority]** Add py.typed marker for mypy type checking (project-wide improvement, all Epic 2 modules)
- **[Low Priority]** Consider log rotation for production deployment (Story 2.5, DecisionLogger enhancement)
- **[Medium Priority]** Add integration test for disk-full scenario (Story 2.5, resilience testing)
