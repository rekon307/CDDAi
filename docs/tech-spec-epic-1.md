# Tech Spec: Epic 1 - Core Infrastructure (Perception and Execution Layer)

**Project:** CDDAi
**Date:** 2025-10-12
**Epic:** Epic 1 - Core Infrastructure
**Author:** Adrian
**Based on:** solution-architecture.md v1.0

---

## Epic Overview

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

### Core Technologies (from solution-architecture.md)

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Runtime environment |
| pexpect | 4.9.0 | Terminal automation (spawn CDDA, send keys, read output) |
| json | stdlib | Parse CDDA JSON data files |
| pathlib | stdlib | File system path handling |
| re | stdlib | Regex for ASCII screen parsing |
| pytest | 7.4.3 | Testing framework |

### Development Tools

| Tool | Version | Purpose |
|------|---------|---------|
| mypy | 1.7.1 | Static type checking |
| black | 23.12.1 | Code formatting |

---

## 2. Component Architecture

### 2.1 Layer Overview

Epic 1 implements **Layers 1 and 2** of the architecture:

```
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
│  │ TerminalController - Spawns/controls CDDA via pexpect │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
                    ┌───────────────┐
                    │  CDDA Game    │
                    │  (Terminal)   │
                    └───────────────┘
```

### 2.2 Component Responsibilities

**Layer 1: Execution**
- **TerminalController**: Manages CDDA process lifecycle, sends keypresses, monitors health

**Layer 2: Perception**
- **ScreenCapture**: Reads ASCII terminal buffer using pexpect
- **ScreenParser**: Extracts structured data from ASCII text (health, thirst, location)
- **JSONReader**: Reads CDDA JSON save files and data files
- **StateComposer**: Merges ASCII + JSON into unified GameState object

---

## 3. Data Models

### 3.1 GameState (Primary Data Model)

**Location:** `src/cddai/models/game_state.py`

**Purpose:** Single source of truth for current game situation

```python
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any

@dataclass
class GameState:
    """Complete snapshot of CDDA game state at a single point in time."""

    # Core vitals (from ASCII + JSON)
    health: int | None           # 0-100, lower is worse, None if unknown
    thirst: str | None           # "Quenched" | "Thirsty" | "Very Thirsty" | "Dehydrated"
    hunger: str | None           # "Full" | "Hungry" | "Very Hungry" | "Starving"
    fatigue: str | None          # "Fresh" | "Tired" | "Exhausted"
    morale: int | None           # Affects performance

    # Location and environment (from ASCII)
    location: str | None         # "Shelter" | "Forest" | "Town"
    visible_items: List[str]     # Items visible on screen
    visible_threats: List[str]   # Monsters/zombies nearby

    # Character state (from JSON)
    inventory: List[Dict[str, Any]]  # All carried items
    skills: Dict[str, int]           # Skill name → level
    world_time: int                  # Minutes since game start

    # Metadata
    turn_number: int                 # Increments each decision
    timestamp: datetime              # Real-world time

    # Validation
    consistency_score: float         # 0.0-1.0, how well ASCII matches JSON
```

**Why This Structure:**
- **Type hints**: Clear types for beginner understanding, enables mypy checking
- **Nullable fields**: ASCII parsing can fail, None indicates unknown
- **Lists for collections**: visible_items, visible_threats, inventory
- **Consistency score**: Validates ASCII and JSON agree

---

## 4. Implementation Details

### 4.1 Component: TerminalController

**File:** `src/cddai/execution/terminal_controller.py`

**Purpose:** Spawn and control CDDA process using pexpect

**Class Definition:**

```python
from pathlib import Path
import pexpect
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class TerminalController:
    """Controls CDDA game process via pexpect."""

    def __init__(self, cdda_path: Path):
        """
        Initialize controller with path to CDDA executable.

        Args:
            cdda_path: Absolute path to CDDA executable
                      Example: /Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles

        Raises:
            FileNotFoundError: If cdda_path doesn't exist
            PermissionError: If cdda_path isn't executable
        """
        if not cdda_path.exists():
            raise FileNotFoundError(f"CDDA executable not found: {cdda_path}")
        if not os.access(cdda_path, os.X_OK):
            raise PermissionError(f"CDDA executable not executable: {cdda_path}")

        self.cdda_path = cdda_path
        self.process: Optional[pexpect.spawn] = None

    def spawn_game(self) -> None:
        """
        Launch CDDA in terminal using pexpect.spawn().

        Implementation:
            process = pexpect.spawn(str(self.cdda_path), encoding='utf-8')
            process.setwinsize(24, 80)  # Standard terminal size

        Error Handling:
            - If spawn fails, raise RuntimeError with helpful message
            - Log spawn event at INFO level

        Post-Condition:
            self.process is not None and self.process.isalive() == True
        """
        logger.info(f"Spawning CDDA process: {self.cdda_path}")
        try:
            self.process = pexpect.spawn(
                str(self.cdda_path),
                encoding='utf-8',
                timeout=30  # 30s for game startup
            )
            self.process.setwinsize(24, 80)  # Standard terminal size
            logger.info("CDDA process spawned successfully")
        except Exception as e:
            logger.error(f"Failed to spawn CDDA: {e}")
            raise RuntimeError(f"Failed to spawn CDDA: {e}")

    def send_keypress(self, key: str) -> None:
        """
        Send single keypress to CDDA (e.g., 'e' for examine).

        Implementation:
            1. Validate key is in VALID_KEYS whitelist
            2. Use self.process.send(key)
            3. Wait briefly (100ms) for game to process

        Error Handling:
            - If key invalid, raise ValueError
            - If process dead, raise RuntimeError
            - Log keypress at DEBUG level

        Args:
            key: Single character keypress

        Raises:
            ValueError: If key not in VALID_KEYS
            RuntimeError: If CDDA process is not alive
        """
        VALID_KEYS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 \n")

        if key not in VALID_KEYS:
            raise ValueError(f"Invalid keypress: {key!r}")

        if not self.is_alive():
            raise RuntimeError("CDDA process is not alive")

        logger.debug(f"Sending keypress: {key!r}")
        self.process.send(key)
        time.sleep(0.1)  # Wait for game to process input

    def is_alive(self) -> bool:
        """Check if CDDA process is still running."""
        return self.process is not None and self.process.isalive()

    def restart(self) -> None:
        """
        Kill current process and spawn new one.

        Implementation:
            1. Close existing process (if alive)
            2. Call spawn_game()

        Use Case:
            Called when CDDA crashes or hangs
        """
        logger.warning("Restarting CDDA process")
        if self.is_alive():
            self.close()
        self.spawn_game()

    def close(self) -> None:
        """
        Gracefully shut down CDDA.

        Implementation:
            1. Send quit commands ('Q', 'y' to confirm)
            2. Wait for clean exit (timeout 5s)
            3. If timeout, force kill

        Post-Condition:
            self.process is None or self.process.isalive() == False
        """
        if not self.is_alive():
            return

        logger.info("Closing CDDA process")
        try:
            # Send quit command
            self.process.send('Q')
            time.sleep(0.5)
            self.process.send('y')  # Confirm quit

            # Wait for clean exit
            self.process.expect(pexpect.EOF, timeout=5)
            logger.info("CDDA closed cleanly")
        except pexpect.TIMEOUT:
            logger.warning("CDDA didn't close cleanly, force killing")
            self.process.kill(signal.SIGTERM)
        finally:
            self.process = None
```

**Key Implementation Notes:**
- **Whitelist validation**: Only allow valid CDDA keypresses (security)
- **Error handling**: Fail fast on missing executable, graceful degradation on process issues
- **Logging**: DEBUG for keypresses, INFO for lifecycle, WARNING for restarts

---

### 4.2 Component: ScreenCapture

**File:** `src/cddai/perception/screen_capture.py`

**Purpose:** Read ASCII terminal output from pexpect buffer

**Class Definition:**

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
        logger.debug("Capturing screen")

        # Wait for output to stabilize
        stable = self._wait_for_stable_output(timeout_ms=500)

        if not stable:
            logger.warning("Screen capture timeout, output may be incomplete")

        # Read terminal buffer
        screen_text = self.terminal.process.before or ""

        logger.debug(f"Captured {len(screen_text)} characters")
        return screen_text

    def _wait_for_stable_output(self, timeout_ms: int = 500) -> bool:
        """
        Wait for terminal output to stabilize (no new text for 100ms).

        Returns:
            True if stabilized, False if timeout
        """
        stable_time_ms = 100
        start_time = time.time()
        last_output_time = start_time

        while (time.time() - start_time) * 1000 < timeout_ms:
            # Check for new output
            # (pexpect implementation detail: would use expect with short timeout)

            if (time.time() - last_output_time) * 1000 >= stable_time_ms:
                return True  # Stable

            time.sleep(0.01)  # 10ms check interval

        return False  # Timeout

    def strip_ansi_codes(self, text: str) -> str:
        """
        Remove ANSI color codes for parsing.

        Implementation:
            Regex: \033\[[0-9;]*m

        Returns:
            Clean ASCII text without color codes
        """
        # ANSI escape sequence pattern
        ansi_pattern = re.compile(r'\033\[[0-9;]*m')
        return ansi_pattern.sub('', text)
```

**Key Implementation Notes:**
- **Stability wait**: Prevent partial screen captures (CDDA renders in chunks)
- **ANSI handling**: Strip color codes before parsing
- **Timeout**: Don't wait forever, partial capture better than hanging

---

### 4.3 Component: ScreenParser

**File:** `src/cddai/perception/screen_parser.py`

**Purpose:** Extract structured game state from ASCII screen

**Class Definition:**

```python
import re
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class ScreenParser:
    """Parses game state from ASCII terminal output."""

    def parse_state(self, screen_text: str) -> Dict[str, Any]:
        """
        Extract structured game state from ASCII screen.

        Args:
            screen_text: Raw ASCII from ScreenCapture (ANSI codes removed)

        Returns:
            Dictionary with parsed fields:
            {
                "health": 95 | None,
                "thirst": "Thirsty" | None,
                "hunger": "Hungry" | None,
                "fatigue": "Tired" | None,
                "morale": 0 | None,
                "location": "Shelter" | None,
                "visible_items": ["water bottle", "can of soup"],
                "visible_threats": []
            }
        """
        logger.debug("Parsing screen state")

        parsed = {
            "health": self._parse_health(screen_text),
            "thirst": self._parse_thirst(screen_text),
            "hunger": self._parse_hunger(screen_text),
            "fatigue": self._parse_fatigue(screen_text),
            "morale": self._parse_morale(screen_text),
            "location": self._parse_location(screen_text),
            "visible_items": self._parse_visible_items(screen_text),
            "visible_threats": self._parse_visible_threats(screen_text)
        }

        logger.debug(f"Parsed state: {parsed}")
        return parsed

    def _parse_health(self, text: str) -> Optional[int]:
        """
        Parse health from status bar.

        Patterns:
            "Health: 95" → 95
            "Health: ???" → None (unknown)
            "HP: 100" → 100

        Returns:
            Health value (0-100) or None if unknown
        """
        patterns = [
            r"Health:\s*(\d+)",
            r"HP:\s*(\d+)"
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))

        # Check for unknown health
        if re.search(r"Health:\s*\?", text):
            return None

        logger.debug("Health not found in screen")
        return None

    def _parse_thirst(self, text: str) -> Optional[str]:
        """
        Parse thirst level from status bar.

        Patterns:
            "Thirst: Quenched" → "Quenched"
            "Thirsty" → "Thirsty"
            "Very Thirsty" → "Very Thirsty"
            "Dehydrated" → "Dehydrated"

        Returns:
            Thirst level string or None if not found
        """
        # Direct matches
        thirst_levels = ["Quenched", "Thirsty", "Very Thirsty", "Dehydrated"]
        for level in thirst_levels:
            if level in text:
                return level

        # Pattern match: "Thirst: Quenched"
        match = re.search(r"Thirst:\s*(\w+(?:\s+\w+)?)", text, re.IGNORECASE)
        if match:
            return match.group(1)

        return None

    def _parse_hunger(self, text: str) -> Optional[str]:
        """Parse hunger level (similar to thirst)."""
        hunger_levels = ["Full", "Hungry", "Very Hungry", "Starving"]
        for level in hunger_levels:
            if level in text:
                return level

        match = re.search(r"Hunger:\s*(\w+(?:\s+\w+)?)", text, re.IGNORECASE)
        if match:
            return match.group(1)

        return None

    def _parse_fatigue(self, text: str) -> Optional[str]:
        """Parse fatigue level."""
        fatigue_levels = ["Fresh", "Tired", "Exhausted"]
        for level in fatigue_levels:
            if level in text:
                return level
        return None

    def _parse_morale(self, text: str) -> Optional[int]:
        """Parse morale (integer value)."""
        match = re.search(r"Morale:\s*(-?\d+)", text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        return None

    def _parse_location(self, text: str) -> Optional[str]:
        """
        Extract current location from screen.

        Patterns vary, CDDA doesn't have consistent location display.
        This is a best-effort parse.
        """
        # Common location indicators
        locations = ["Shelter", "Forest", "Town", "Road", "Field"]
        for location in locations:
            if location in text:
                return location
        return None

    def _parse_visible_items(self, text: str) -> List[str]:
        """
        Find items mentioned on screen.

        Implementation:
            Pattern matching for common item names.
            This is approximate - will improve with testing.

        Returns:
            List of item names (may have false positives)
        """
        # Common early-game items
        items = [
            "water bottle", "can of soup", "backpack", "knife",
            "flashlight", "batteries", "matches", "lighter"
        ]

        found_items = []
        for item in items:
            if item in text.lower():
                found_items.append(item)

        return found_items

    def _parse_visible_threats(self, text: str) -> List[str]:
        """
        Detect threats (zombies, monsters) on screen.

        Implementation:
            Pattern matching for common enemy names.

        Returns:
            List of threat names
        """
        threats = ["zombie", "zombie dog", "giant rat", "mi-go"]
        found_threats = []
        for threat in threats:
            if threat in text.lower():
                found_threats.append(threat)
        return found_threats
```

**Key Implementation Notes:**
- **Multiple patterns**: Try several regex patterns for robustness
- **Case-insensitive**: CDDA formatting can vary
- **Best-effort**: ASCII parsing is approximate, JSON validation will confirm
- **Extensible**: Add more patterns as discovered during testing

---

### 4.4 Component: JSONReader

**File:** `src/cddai/perception/json_reader.py`

**Purpose:** Read CDDA JSON save files and data files

**Class Definition:**

```python
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class JSONReader:
    """Reads CDDA JSON data files."""

    def __init__(self, cdda_data_path: Path):
        """
        Initialize with path to CDDA data directory.

        Args:
            cdda_data_path: Path to CDDA data directory
                           Example: ~/.local/share/cataclysm-dda
        """
        self.data_path = cdda_data_path
        self.cache: Dict[str, Any] = {}  # Simple cache for frequently read files

    def read_save_file(self, character_name: str = "default") -> Dict[str, Any]:
        """
        Read current character save file.

        Implementation:
            1. Locate save file: {data_path}/save/{character_name}.sav
            2. Parse JSON
            3. Extract relevant fields (health, thirst, hunger, inventory, skills, world_time)

        Returns:
            {
                "health": 100,
                "thirst": 340,  # Higher = more thirsty (CDDA internal representation)
                "hunger": 0,    # 0 = full
                "fatigue": 0,   # 0 = fresh
                "morale": 0,
                "inventory": [...],
                "skills": {...},
                "world_time": 480  # Minutes since game start
            }

        Error Handling:
            - If save file not found, return empty dict (game not started yet)
            - If JSON invalid, raise ValueError
        """
        save_file = self.data_path / "save" / f"{character_name}.sav"

        if not save_file.exists():
            logger.warning(f"Save file not found: {save_file}")
            return {}

        try:
            with open(save_file, 'r') as f:
                data = json.load(f)

            # Extract relevant fields
            # (CDDA save file structure is complex, simplify here)
            return {
                "health": data.get("health", 100),
                "thirst": data.get("thirst", 0),
                "hunger": data.get("hunger", 0),
                "fatigue": data.get("fatigue", 0),
                "morale": data.get("morale", 0),
                "inventory": data.get("inventory", []),
                "skills": data.get("skills", {}),
                "world_time": data.get("world_time", 0)
            }

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in save file: {e}")
            raise ValueError(f"Corrupted save file: {save_file}")

    def get_item_definition(self, item_id: str) -> Optional[Dict[str, Any]]:
        """
        Look up item stats from game data files.

        Implementation:
            1. Check cache first
            2. If not cached, search {data_path}/data/json/items/*.json
            3. Cache result

        Args:
            item_id: CDDA item ID (e.g., "water_clean", "knife_combat")

        Returns:
            Item definition dict or None if not found

        Caching:
            Items cached indefinitely (don't change during session)
        """
        cache_key = f"item_{item_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        # Search item JSON files
        items_dir = self.data_path / "data" / "json" / "items"
        if not items_dir.exists():
            logger.warning(f"Items directory not found: {items_dir}")
            return None

        for item_file in items_dir.glob("*.json"):
            try:
                with open(item_file, 'r') as f:
                    data = json.load(f)

                # CDDA JSON can be a list or a single object
                items = data if isinstance(data, list) else [data]

                for item in items:
                    if item.get("id") == item_id:
                        self.cache[cache_key] = item
                        return item

            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON in file: {item_file}")
                continue

        logger.debug(f"Item not found: {item_id}")
        return None

    def get_recipe(self, recipe_id: str) -> Optional[Dict[str, Any]]:
        """Get crafting recipe details (similar to get_item_definition)."""
        cache_key = f"recipe_{recipe_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        recipes_dir = self.data_path / "data" / "json" / "recipes"
        if not recipes_dir.exists():
            return None

        for recipe_file in recipes_dir.glob("*.json"):
            try:
                with open(recipe_file, 'r') as f:
                    data = json.load(f)

                recipes = data if isinstance(data, list) else [data]
                for recipe in recipes:
                    if recipe.get("result") == recipe_id:
                        self.cache[cache_key] = recipe
                        return recipe

            except json.JSONDecodeError:
                continue

        return None
```

**Key Implementation Notes:**
- **Caching strategy**: Cache item/recipe definitions (static), re-read save file every turn (dynamic)
- **Graceful failures**: Return None or empty dict on missing files (don't crash)
- **CDDA JSON structure**: CDDA JSON can be list or single object, handle both

---

### 4.5 Component: StateComposer

**File:** `src/cddai/perception/state_composer.py`

**Purpose:** Merge ASCII and JSON into unified GameState

**Class Definition:**

```python
import logging
from datetime import datetime
from typing import Dict, Any
from ..models.game_state import GameState

logger = logging.getLogger(__name__)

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

        Args:
            ascii_data: Parsed data from ScreenParser
            json_data: Data from JSONReader
            turn_number: Current turn count

        Returns:
            GameState object with merged data
        """
        logger.debug(f"Composing state for turn {turn_number}")

        # Merge vitals (prefer ASCII for immediate, JSON as fallback)
        health = self._merge_field(
            ascii_data.get("health"),
            json_data.get("health"),
            "health"
        )

        thirst = ascii_data.get("thirst")  # ASCII is more immediate
        hunger = ascii_data.get("hunger")
        fatigue = ascii_data.get("fatigue")
        morale = ascii_data.get("morale") or json_data.get("morale")

        # Location (ASCII is source of truth)
        location = ascii_data.get("location")

        # Items and threats (ASCII only)
        visible_items = ascii_data.get("visible_items", [])
        visible_threats = ascii_data.get("visible_threats", [])

        # Inventory and skills (JSON only)
        inventory = json_data.get("inventory", [])
        skills = json_data.get("skills", {})

        # World time (JSON only)
        world_time = json_data.get("world_time", 0)

        # Calculate consistency score
        consistency_score = self._calculate_consistency(ascii_data, json_data)

        # Create GameState
        state = GameState(
            health=health,
            thirst=thirst,
            hunger=hunger,
            fatigue=fatigue,
            morale=morale,
            location=location,
            visible_items=visible_items,
            visible_threats=visible_threats,
            inventory=inventory,
            skills=skills,
            world_time=world_time,
            turn_number=turn_number,
            timestamp=datetime.now(),
            consistency_score=consistency_score
        )

        logger.debug(f"State composed: consistency={consistency_score:.2f}")
        return state

    def _merge_field(
        self,
        ascii_val: Any,
        json_val: Any,
        field_name: str
    ) -> Any:
        """
        Merge a single field from ASCII and JSON.

        Logic:
        - If ASCII is None, use JSON
        - If JSON is None, use ASCII
        - If both present, prefer ASCII (more immediate)
        - If both present and numeric, validate within ±5

        Returns:
            Merged value
        """
        if ascii_val is None:
            return json_val

        if json_val is None:
            return ascii_val

        # Both present, validate if numeric
        if isinstance(ascii_val, int) and isinstance(json_val, int):
            diff = abs(ascii_val - json_val)
            if diff > 5:
                logger.warning(
                    f"ASCII/JSON mismatch for {field_name}: "
                    f"ASCII={ascii_val}, JSON={json_val} (diff={diff})"
                )

        return ascii_val  # Prefer ASCII

    def _calculate_consistency(
        self,
        ascii_data: Dict[str, Any],
        json_data: Dict[str, Any]
    ) -> float:
        """
        Calculate consistency score (0.0-1.0).

        Logic:
        - Compare fields present in both sources
        - Count matches / total comparable fields
        - 1.0 = perfect agreement, 0.0 = complete mismatch

        Returns:
            Consistency score 0.0-1.0
        """
        comparable_fields = ["health", "morale"]
        matches = 0
        total = 0

        for field in comparable_fields:
            ascii_val = ascii_data.get(field)
            json_val = json_data.get(field)

            if ascii_val is not None and json_val is not None:
                total += 1
                if isinstance(ascii_val, int) and isinstance(json_val, int):
                    if abs(ascii_val - json_val) <= 5:
                        matches += 1
                elif ascii_val == json_val:
                    matches += 1

        if total == 0:
            return 1.0  # No comparable fields, assume consistent

        return matches / total
```

**Key Implementation Notes:**
- **Conflict resolution**: Prefer ASCII for immediate values (health, thirst), JSON for complete state (inventory)
- **Validation**: Numeric fields should match within ±5, log warnings on mismatch
- **Consistency scoring**: Transparent metric for debugging (low scores indicate parsing issues)

---

## 5. Testing Strategy

### 5.1 Unit Testing

**Test Files:**
- `tests/unit/test_terminal_controller.py`
- `tests/unit/test_screen_parser.py`
- `tests/unit/test_json_reader.py`
- `tests/unit/test_state_composer.py`

**Approach:**
- Mock pexpect.spawn for TerminalController
- Use fixture ASCII screens for ScreenParser
- Use fixture JSON files for JSONReader
- Use fixture data for StateComposer

**Example Test (ScreenParser):**

```python
# tests/unit/test_screen_parser.py
import pytest
from cddai.perception.screen_parser import ScreenParser

def test_parse_health_numeric():
    """Test parsing numeric health value."""
    screen_text = "Health: 95  Thirst: Quenched"
    parser = ScreenParser()
    result = parser.parse_state(screen_text)
    assert result["health"] == 95

def test_parse_health_unknown():
    """Test parsing unknown health (???)."""
    screen_text = "Health: ???  Thirst: Thirsty"
    parser = ScreenParser()
    result = parser.parse_state(screen_text)
    assert result["health"] is None

def test_parse_thirst_levels():
    """Test all thirst levels."""
    parser = ScreenParser()
    test_cases = [
        ("Thirst: Quenched", "Quenched"),
        ("Thirst: Thirsty", "Thirsty"),
        ("Thirst: Very Thirsty", "Very Thirsty"),
        ("Thirst: Dehydrated", "Dehydrated")
    ]
    for text, expected in test_cases:
        result = parser.parse_state(text)
        assert result["thirst"] == expected
```

**Fixture Setup:**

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
```

---

### 5.2 Integration Testing

**Test File:** `tests/integration/test_perception_layer.py`

**Approach:**
- Spawn real CDDA process (requires CDDA installed)
- Capture actual screen, parse, read JSON, compose state
- Verify full pipeline works end-to-end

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
    # Setup components
    capture = ScreenCapture(cdda_session)
    parser = ScreenParser()
    json_reader = JSONReader(Path.home() / ".local/share/cataclysm-dda")
    composer = StateComposer()

    # Execute pipeline
    screen_text = capture.capture_screen()
    clean_text = capture.strip_ansi_codes(screen_text)
    ascii_data = parser.parse_state(clean_text)
    json_data = json_reader.read_save_file()
    game_state = composer.compose_state(ascii_data, json_data, turn=1)

    # Verify
    assert game_state.health is not None
    assert game_state.thirst is not None
    assert game_state.consistency_score > 0.7  # ASCII and JSON mostly agree
```

---

### 5.3 Test Fixtures

**Directory:** `tests/fixtures/`

**Required Fixtures:**

1. **Sample ASCII Screens** (`sample_screens/`)
   - `healthy_state.txt`: Full health, no threats
   - `critical_thirst.txt`: Dehydrated state
   - `combat.txt`: Zombie nearby
   - `inventory.txt`: Examining inventory

2. **Sample JSON Files** (`sample_json/`)
   - `save_file_day1.json`: Early game save
   - `item_water_clean.json`: Water item definition
   - `recipe_stone_knife.json`: Crafting recipe

**Creating Fixtures:**
- Run CDDA manually, capture actual screens (save terminal output)
- Copy CDDA JSON files from installation

---

## 6. Implementation Roadmap

### Phase 1: Foundation (Days 1-3)

**Day 1:**
1. Project setup
   - Create virtual environment
   - Install dependencies (pexpect, pytest)
   - Create directory structure (src/cddai/, tests/)
2. Implement TerminalController
   - Basic spawn/close methods
   - Unit tests with mocked pexpect

**Day 2:**
3. Implement ScreenCapture
   - Basic capture_screen() method
   - ANSI code stripping
   - Unit tests
4. Integration test: Spawn CDDA, capture screen, print output

**Day 3:**
5. Implement ScreenParser
   - Vitals parsing (health, thirst, hunger)
   - Unit tests with fixture screens
6. Add fixture screens (healthy, critical)

---

### Phase 2: JSON Reading and State Composition (Days 4-6)

**Day 4:**
7. Implement JSONReader
   - read_save_file() method
   - Basic error handling
   - Unit tests with fixture JSON

**Day 5:**
8. Implement StateComposer
   - compose_state() method
   - Consistency scoring
   - Unit tests

**Day 6:**
9. Integration test: Full perception pipeline
   - Capture → Parse → Read JSON → Compose → GameState
10. Debug and fix integration issues

---

### Phase 3: Error Handling and Polish (Days 7+)

**Day 7:**
11. Add error handling patterns
    - Retry logic for transient errors
    - Graceful degradation for missing data
12. Add logging throughout

**Day 8+:**
13. Testing and bug fixes
14. Prepare for Epic 2 (Decision Layer)

---

## Acceptance Criteria

Epic 1 is complete when:

1. ✅ **TerminalController** can spawn CDDA, send keypresses, detect crashes, restart
2. ✅ **ScreenCapture** reliably captures ASCII screen (no missed updates)
3. ✅ **ScreenParser** extracts all vitals (health, thirst, hunger, fatigue, morale) from sample screens
4. ✅ **JSONReader** reads save file and item definitions
5. ✅ **StateComposer** creates GameState with >0.8 consistency score
6. ✅ Integration test: Capture state for 30 consecutive turns without crashes
7. ✅ Unit test coverage: >80% for all components
8. ✅ No missed keypresses or I/O sync issues observed

---

## Dependencies and Constraints

**Dependencies:**
- CDDA latest stable installed on macOS
- Python 3.11+ with pexpect 4.9.0

**Constraints:**
- macOS only (Darwin 25.0.0)
- Terminal size: 80x24 (standard)
- CDDA version locked (latest stable at time of implementation)

**Blockers:**
- Epic 2 (Decision Layer) depends on Epic 1 GameState output

---

**Document Version:** 1.0
**Status:** Ready for Implementation
**Next:** Begin Phase 1, Day 1 (Project Setup + TerminalController)

---

## Post-Review Follow-ups

Following Senior Developer Review of Story 1.4 (StateComposer) on 2025-10-12:

### High Priority
1. **Add Package Installation Configuration:** Create `pyproject.toml` at project root to enable standard `pip install -e .` workflow and eliminate `PYTHONPATH` manipulation requirement for tests (Story 1.4, AC #10)

2. **Modernize Type Hints:** Update GameState dataclass to use PEP 604 syntax (`int | None` instead of `Optional[int]`) to match tech spec section 3.1 and leverage Python 3.10+ features (Story 1.4, AC #1, lines 14-19 of src/cddai/models/game_state.py)

### Medium Priority
3. **Fix Timestamp Default Factory:** Change `field(default_factory=datetime.now)` to `field(default_factory=lambda: datetime.now())` to ensure unique timestamps per GameState instance (Story 1.4, AC #7, line 26 of src/cddai/models/game_state.py)

4. **Add Return Type Hints:** Add explicit return type annotations to StateComposer helper methods `_as_list`, `_as_dict`, `_as_int` for improved type safety (Story 1.4, AC #2, lines 134-161 of src/cddai/perception/state_composer.py)

5. **Create Development Requirements File:** Add `requirements-dev.txt` with pinned versions of mypy (1.7.1), black (23.12.1), and pytest-cov (>=4.0) per section 1 technology stack

### Low Priority
6. **Document Performance Optimization:** Add inline comment explaining `slots=True` rationale (~40% memory reduction for high-frequency instantiation) at GameState dataclass decorator (Story 1.4, line 10 of src/cddai/models/game_state.py)

7. **Enhance Test Coverage:** Add test case for `_normalize_ascii_value` edge cases including whitespace handling and empty string preservation (Story 1.4, AC #9)

**Review Outcome:** Changes Requested
**Blocker Status:** No blocking issues; all acceptance criteria met; recommendations enhance production readiness and maintainability

---

Following Senior Developer Review of Story 1.5 (Error Handling and Session Management) on 2025-10-12:

### Medium Priority
8. **Add Thread Safety for Health Check:** Add `threading.Lock` around `last_activity_time` access in `check_health()` or document single-threaded constraint in docstring to prevent race conditions in future multi-threaded game loop (Story 1.5, AC #2, terminal_controller.py:85-124)

9. **Fix Log File Overwrite Issue:** Change FileHandler `mode="w"` to `mode="a"` or add millisecond precision to timestamp format to prevent log loss when multiple sessions start in same second (Story 1.5, AC #10, logging_config.py:50)

10. **Enhance Cleanup Verification:** Add explicit zombie process check using `os.waitpid(pid, os.WNOHANG)` in `_verify_cleanup()` method after process termination (Story 1.5, AC #6, session_manager.py:178-193)

### Low Priority
11. **Extract Magic Number Constants:** Create named constants for sleep durations (e.g., `KEYPRESS_WAIT_S = 0.1`, `QUIT_SEQUENCE_DELAY_MS = 500`) to improve maintainability (Story 1.5, AC #3, #5, terminal_controller.py:70,135; session_manager.py:126)

12. **Add Security - Log File Permissions:** Explicitly set log file permissions to `0o600` (owner read/write only) after file creation to prevent information disclosure (Story 1.5, logging_config.py:48)

13. **Document Logging Constraints:** Create or update docs/coding-standards.md to document what information should NOT be logged (passwords, API keys, sensitive data) to prevent accidental security issues (Story 1.5)

**Review Outcome:** Approve with Recommendations
**Blocker Status:** No blocking issues; all critical functionality production-ready; recommendations are non-blocking enhancements for future iterations
