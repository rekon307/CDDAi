"""Menu navigation system for CDDA startup and character creation."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from cddai.execution.terminal_controller import TerminalController
    from cddai.perception.screen_capture import ScreenCapture

logger = logging.getLogger(__name__)


class MenuNavigator:
    """Navigate CDDA menus from main menu to gameplay."""

    def __init__(
        self,
        terminal: "TerminalController",
        screen_capture: "ScreenCapture",
    ) -> None:
        self.terminal = terminal
        self.screen_capture = screen_capture

    def navigate_to_gameplay(
        self,
        use_quickstart: bool = True,
        max_attempts: int = 30,
    ) -> bool:
        """
        Navigate from CDDA main menu through to actual gameplay.

        Args:
            use_quickstart: If True, attempt to use quickstart/shelter start scenario
            max_attempts: Maximum number of navigation attempts

        Returns:
            bool: True if successfully reached gameplay, False otherwise
        """
        logger.info("Starting menu navigation to gameplay")

        self.screen_capture.start_logging()

        for attempt in range(1, max_attempts + 1):
            # Capture current screen
            screen = self.screen_capture.capture_screen()
            clean_screen = self.screen_capture.strip_ansi_codes(screen)

            # Detect current menu state
            state = self._detect_menu_state(clean_screen)
            logger.debug("Attempt %d: Detected state '%s'", attempt, state)

            if state == "gameplay":
                logger.info("Successfully navigated to gameplay after %d attempts", attempt)
                return True

            # Execute navigation for current state
            if state == "main_menu":
                self._navigate_main_menu(use_quickstart)
            elif state == "world_selection":
                self._navigate_world_selection()
            elif state == "character_creation":
                self._navigate_character_creation(use_quickstart)
            elif state == "scenario_selection":
                self._navigate_scenario_selection(use_quickstart)
            elif state == "loading":
                logger.debug("Waiting for load screen...")
                time.sleep(2)
            else:
                logger.warning("Unknown menu state '%s', attempting cautious navigation", state)
                self._handle_unknown_state(clean_screen)

            # Pause to allow CDDA to process keypress and update screen
            # Screen capture takes ~0.6s, so 2.5s total gives CDDA ~1.9s to respond
            time.sleep(2.5)

        logger.error("Failed to reach gameplay after %d attempts", max_attempts)
        return False

    def _detect_menu_state(self, screen: str) -> str:
        """
        Detect which menu/screen CDDA is currently showing.

        Returns:
            str: One of: main_menu, world_selection, character_creation,
                 scenario_selection, loading, gameplay, unknown
        """
        screen_lower = screen.lower()

        # Check for gameplay indicators
        if self._is_gameplay_screen(screen):
            return "gameplay"

        # Check for world selection FIRST (more specific than main menu)
        if "select a world" in screen_lower or "create world" in screen_lower:
            return "world_selection"

        # Check for character creation/selection BEFORE main menu (character screen also has "New Game" in menu bar)
        # Look for "Play Now!" (character screen) or character types or customization options
        if ("play now" in screen_lower or
            "custom character" in screen_lower or
            "random character" in screen_lower or
            "preset character" in screen_lower or
            ("character" in screen_lower and ("name" in screen_lower or "points" in screen_lower))):
            return "character_creation"

        # Check for main menu (after ruling out more specific screens)
        if "new game" in screen_lower or "load game" in screen_lower:
            logger.debug("Found main menu indicators: new_game=%s load_game=%s",
                        "new game" in screen_lower, "load game" in screen_lower)
            return "main_menu"

        # Check for scenario selection
        if "scenario" in screen_lower and "select" in screen_lower:
            return "scenario_selection"

        # Check for loading screen
        if "loading" in screen_lower or "please wait" in screen_lower:
            return "loading"

        if "are you sure you want" in screen_lower:
            return "confirmation_dialog"

        if "save game" in screen_lower and "quit" in screen_lower:
            return "confirmation_dialog"

        # Log what we're seeing when returning unknown
        logger.debug("No menu patterns matched. Screen preview (first 200 chars): %s", screen[:200])
        return "unknown"

    def _is_gameplay_screen(self, screen: str) -> bool:
        """
        Check if screen shows actual gameplay (not menus).

        Gameplay indicators:
        - Character stats visible (Health, Thirst, Hunger)
        - Movement indicators
        - Turn counter
        - Less than 50% of screen is menu text
        """
        screen_lower = screen.lower()

        # Strong gameplay indicators
        gameplay_indicators = [
            "health:",
            "thirst:",
            "hunger:",
            "fatigue:",
            "turn:",
        ]

        indicator_count = sum(1 for ind in gameplay_indicators if ind in screen_lower)

        # If we see multiple gameplay indicators, we're in gameplay
        if indicator_count >= 2:
            return True

        # Check for lack of menu keywords
        menu_keywords = ["menu", "select", "create", "load", "press", "continue"]
        menu_count = sum(1 for kw in menu_keywords if kw in screen_lower)

        # If very few menu keywords and some gameplay indicators
        if indicator_count >= 1 and menu_count == 0:
            return True

        return False

    def _navigate_main_menu(self, use_quickstart: bool) -> None:
        """Navigate the main menu."""
        logger.debug("Navigating main menu")

        if use_quickstart:
            # Try to press 'N' for new game, then look for quickstart option
            self._send_key_sequence(["n"])
        else:
            # Standard new game
            self._send_key_sequence(["n"])

    def _navigate_world_selection(self) -> None:
        """Navigate world selection menu."""
        logger.debug("Navigating world selection")

        # Try to select first world or create new one
        # Typical: Press Enter to select highlighted world
        # Or press Tab to switch to "Create World" and Enter
        self._send_key_sequence(["\n"])

    def _navigate_character_creation(self, use_quickstart: bool) -> None:
        """Navigate character creation menu."""
        logger.debug("Navigating character creation")

        if use_quickstart:
            # Navigate to "Play Now!" option using arrow keys
            # Character menu order: Custom Character → Random Character → Play Now!
            # Need two Enters: first selects option, second confirms/starts
            self._send_key_sequence(["Down Arrow", "Down Arrow", "\n", "\n"])
        else:
            # Start with default character (first option or Play Now!)
            self._send_key_sequence(["Down Arrow", "Down Arrow", "\n", "\n"])

    def _navigate_scenario_selection(self, use_quickstart: bool) -> None:
        """Navigate scenario selection menu."""
        logger.debug("Navigating scenario selection")

        if use_quickstart:
            # Try to find "Shelter Start" or similar quick scenario
            # This often requires searching or selecting from list
            # Common: '/' to search, type "shelter", Enter to select
            self._send_key_sequence(["/", "s", "h", "e", "l", "t", "e", "r", "\n"])
        else:
            # Select default scenario
            self._send_key_sequence(["\n"])

    def _send_key_sequence(self, keys: list[str], delay: float = 0.3) -> None:
        """
        Send a sequence of keypresses with delays.

        Args:
            keys: List of keys to send
            delay: Delay in seconds between keypresses
        """
        for key in keys:
            self.terminal.send_keypress(key)
            time.sleep(delay)

    def _handle_unknown_state(self, screen: str) -> None:
        """Fallback navigation when the menu state is not recognized."""
        lower = screen.lower()

        if "save" in lower and "quit" in lower:
            logger.debug("Detected save/quit prompt, responding with 'n'")
            self._send_key_sequence(["Esc", "n"])
            return

        if "press space" in lower:
            logger.debug("Detected continue prompt, sending space")
            self._send_key_sequence([" "])
            return

        if "press enter" in lower or "press return" in lower:
            logger.debug("Detected enter prompt, sending RETURN")
            self._send_key_sequence(["RETURN"])
            return

        # Default: send Esc to try to back out of the menu.
        logger.debug("Fallback unknown state handling: sending Esc")
        self._send_key_sequence(["Esc"])

    def quick_start_new_game(self) -> bool:
        """
        Shortcut method to quickly start a new game with defaults.

        This uses known keypress sequences for the most common CDDA setup:
        - Default world (or create if none)
        - Random character
        - Shelter start scenario

        Returns:
            bool: True if successfully started, False otherwise
        """
        logger.info("Attempting quick start new game")

        self.screen_capture.start_logging()

        # Wait for CDDA to fully initialize (increased from 2s to 7s for reliable menu rendering)
        time.sleep(7)

        # Quick start sequence based on actual CDDA menu structure:
        # After diagnostic analysis, we reach character menu with:
        # - Custom Character (position 0)
        # - Random Character (position 1)
        # - Play Now! (Default Scenario) (position 2) ← target
        # - Play Now! (position 3)

        quick_start_sequence = [
            "n",           # New game
            "\n",          # Select world (or create default)
            "Down Arrow",  # Navigate down in character menu (from Custom → Random)
            "Down Arrow",  # Navigate down again (from Random → Play Now!)
            "\n",          # Select "Play Now!"
            "\n",          # Confirm any additional prompts
        ]

        logger.debug("Sending quick start sequence: %s", quick_start_sequence)
        self._send_key_sequence(quick_start_sequence, delay=1.0)

        # Wait for game to start
        time.sleep(3)

        # Verify we're in gameplay
        screen = self.screen_capture.capture_screen()
        clean_screen = self.screen_capture.strip_ansi_codes(screen)

        if self._is_gameplay_screen(clean_screen):
            logger.info("Quick start successful - in gameplay")
            return True
        else:
            logger.warning("Quick start may have failed - not detecting gameplay")
            # Fall back to full navigation
            return self.navigate_to_gameplay(use_quickstart=True, max_attempts=20)
