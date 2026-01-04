"""Claude decision loop interface for querying AI suggestions."""

from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Dict, Iterable, Optional, Set, TYPE_CHECKING

from cddai.models.game_state import GameState

if TYPE_CHECKING:  # pragma: no cover - typing aid only
    from cddai.knowledge.knowledge_base import KnowledgeBase

logger = logging.getLogger(__name__)


class AIInterface:
    """Communicates with Claude CLI to obtain next-step decisions."""

    DEFAULT_COMMAND = ("claude", "code")

    def __init__(
        self,
        timeout_seconds: int = 30,
        max_retries: int = 3,
        cli_command: Iterable[str] | None = None,
        guided_mode: bool = False,
        file_based_mode: bool = False,
        api_mode: bool = False,
        api_key: str | None = None,
        api_base_url: str | None = None,
        api_model: str = "anthropic/claude-sonnet-4.5",
        decision_file: Path = Path("/tmp/cdda_decision.json"),
        prompt_file: Path = Path("/tmp/cdda_prompt.txt"),
    ) -> None:
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._cli_command = tuple(cli_command) if cli_command else self.DEFAULT_COMMAND
        self.guided_mode = guided_mode
        self.file_based_mode = file_based_mode
        self.api_mode = api_mode
        self.api_key = api_key
        self.api_base_url = api_base_url
        self.api_model = api_model
        self.decision_file = decision_file
        self.prompt_file = prompt_file
        self._key_cache: dict[Path, Set[str]] = {}
        self._anthropic_client = None

    def query_claude(
        self,
        state: GameState,
        knowledge: str,
        goal: str,
        knowledge_base: Optional["KnowledgeBase"] = None,
    ) -> Dict[str, str]:
        """
        Execute the decision workflow: build prompt, call CLI, parse, validate.

        Args:
            state: Current game state snapshot.
            knowledge: Domain knowledge text relevant to the situation.
            goal: High-level player objective.
            knowledge_base: KnowledgeBase instance for validating keypresses.

        Returns:
            Parsed Claude response containing ``action`` and ``reasoning``.

        Raises:
            RuntimeError: When all retries are exhausted without a valid response.
        """
        prompt = self._build_prompt(state, knowledge, goal)
        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                if self.file_based_mode:
                    raw = self._call_claude_file_based(prompt)
                elif self.guided_mode:
                    raw = self._call_claude_interactive(prompt)
                elif self.api_mode:
                    raw = self._call_claude_api(prompt)
                else:
                    raw = self._call_claude_cli(prompt)
                parsed = self._parse_response(raw)
                if knowledge_base is not None and not self.validate_action(
                    parsed["action"], knowledge_base
                ):
                    raise ValueError(f"Invalid action '{parsed['action']}' from Claude")
                logger.debug("Claude decision obtained on attempt %d", attempt)
                return parsed
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "Claude query failed on attempt %d/%d: %s",
                    attempt,
                    self.max_retries,
                    exc,
                )
                if attempt == self.max_retries:
                    break
                sleep_seconds = 2 ** (attempt - 1)
                logger.debug("Sleeping %.1f seconds before retry", sleep_seconds)
                time.sleep(sleep_seconds)

        raise RuntimeError(
            f"Claude API failed after {self.max_retries} attempts"
        ) from last_error

    def _build_prompt(self, state: GameState, knowledge: str, goal: str) -> str:
        """Build a structured prompt with GOAL, STATE, KNOWLEDGE, INSTRUCTION."""
        goal_text = goal.strip() if goal else "No explicit goal provided."
        knowledge_text = knowledge.strip() if knowledge else "No additional knowledge."
        prompt = (
            "GOAL:\n"
            f"{goal_text}\n\n"
            "STATE:\n"
            f"- Turn: {state.turn_number}\n"
            f"- Health: {self._format_field(state.health)}\n"
            f"- Thirst: {self._format_field(state.thirst)}\n"
            f"- Hunger: {self._format_field(state.hunger)}\n"
            f"- Fatigue: {self._format_field(state.fatigue)}\n"
            f"- Morale: {self._format_field(state.morale)}\n"
            f"- Location: {self._format_field(state.location)}\n"
            f"- UI: {self._format_ui(state)}\n"
            f"- Nearby Items: {self._format_collection(state.visible_items)}\n"
            f"- Nearby Threats: {self._format_collection(state.visible_threats)}\n"
            f"- World Time: {self._format_world_time(state.world_time)}\n\n"
            "KNOWLEDGE:\n"
            f"{knowledge_text}\n\n"
            "INSTRUCTION:\n"
            "You are controlling Cataclysm: Dark Days Ahead. Based on the GOAL,"
            " STATE, and KNOWLEDGE sections, choose the single most appropriate"
            " keypress to execute next. Respond strictly in JSON with the schema:\n"
            '{"action": "key", "reasoning": "short explanation"}\n'
            "Provide only JSON with no extra narration. Use valid CDDA keybindings."
        )
        logger.debug("Prompt built (%d characters)", len(prompt))
        return prompt

    def _call_claude_cli(self, prompt: str) -> str:
        """Invoke Claude CLI command and return stdout."""
        command = [*self._cli_command, prompt]
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=self.timeout_seconds,
        )

        if result.returncode != 0:
            raise subprocess.CalledProcessError(
                result.returncode, result.args, result.stderr
            )

        return result.stdout

    def _call_claude_interactive(self, prompt: str) -> str:
        """
        Interactive guided mode - display prompt and wait for decision input.

        This mode leverages the user's Claude Code subscription by presenting
        the decision prompt and waiting for the user (or Claude Code session)
        to provide a decision response in JSON format.
        """
        print("\n" + "=" * 80)
        print("CDDA AI DECISION PROMPT")
        print("=" * 80)
        print(prompt)
        print("=" * 80)
        print("\nProvide decision as JSON (format: {\"action\": \"key\", \"reasoning\": \"why\"}):")
        print("Or type 'auto' for semi-random fallback, 'quit' to stop session")
        print("-" * 80)

        response = input().strip()

        # Handle special commands
        if response.lower() == 'quit':
            raise KeyboardInterrupt("User requested session termination")

        if response.lower() == 'auto':
            # Fallback: generate a simple movement decision
            import random
            actions = ['k', 'j', 'h', 'l', 'e', 'g', 'i']
            action = random.choice(actions)
            response = json.dumps({
                "action": action,
                "reasoning": "Auto-generated fallback decision"
            })
            print(f"AUTO: {response}")

        return response

    def _call_claude_file_based(self, prompt: str) -> str:
        """
        Write prompt to file, wait for Claude Code to create decision file.

        For use with Claude Code in this terminal session - no API costs!
        """
        # Write prompt to file
        with open(self.prompt_file, "w") as f:
            f.write(prompt)

        print("\n" + "="*80)
        print("⏳ WAITING FOR CLAUDE CODE DECISION...")
        print(f"📁 Create decision file: {self.decision_file}")
        print(f"📄 Full prompt saved to: {self.prompt_file}")
        print("="*80 + "\n")

        # Wait for decision file (with timeout)
        start_time = time.time()
        while time.time() - start_time < self.timeout_seconds:
            if self.decision_file.exists():
                try:
                    with open(self.decision_file) as f:
                        decision_json = f.read()

                    # Validate it's JSON
                    json.loads(decision_json)

                    # Clean up file
                    self.decision_file.unlink()

                    print(f"✅ Decision received from Claude Code")
                    return decision_json

                except (json.JSONDecodeError, Exception) as e:
                    logger.warning(f"Invalid decision file: {e}")
                    if self.decision_file.exists():
                        self.decision_file.unlink()
                    time.sleep(0.5)
                    continue

            time.sleep(0.5)

        raise TimeoutError(f"Claude Code did not provide decision within {self.timeout_seconds}s")

    def _call_claude_api(self, prompt: str) -> str:
        """
        Call Claude API directly using requests (works with OpenRouter and Anthropic).

        Supports both Anthropic API and OpenRouter with cost tracking.
        """
        try:
            import requests
        except ImportError:
            raise RuntimeError(
                "requests package not installed. Run: pip install requests"
            )

        if self.api_key is None:
            raise ValueError("API key required for API mode")

        # Determine API endpoint and format
        if self.api_base_url and "openrouter" in self.api_base_url:
            # OpenRouter uses OpenAI-compatible format
            api_url = f"{self.api_base_url}/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/yourusername/CDDAi",
                "X-Title": "CDDAi - CDDA Autonomous Agent"
            }
            # OpenAI format
            payload = {
                "model": self.api_model,
                "max_tokens": 1024,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            use_openai_format = True
        else:
            # Direct Anthropic API (Messages API format)
            api_url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            # Anthropic format
            payload = {
                "model": self.api_model,
                "max_tokens": 1024,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            use_openai_format = False

        # Make API call
        try:
            logger.debug("Calling API: %s (model: %s)", api_url, self.api_model)
            logger.debug("Prompt length: %d chars", len(prompt))

            response = requests.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=self.timeout_seconds
            )

            # Check for HTTP errors
            if response.status_code != 200:
                error_detail = response.text
                logger.error(f"API returned status {response.status_code}: {error_detail}")
                raise RuntimeError(f"API error {response.status_code}: {error_detail}")

            # Parse response
            result = response.json()

            # Log usage for cost tracking
            if "usage" in result:
                usage = result["usage"]
                input_tokens = usage.get('input_tokens') or usage.get('prompt_tokens', 0)
                output_tokens = usage.get('output_tokens') or usage.get('completion_tokens', 0)
                logger.debug(
                    "API usage - Input tokens: %s, Output tokens: %s",
                    input_tokens,
                    output_tokens,
                )

            # Extract text content based on format
            if use_openai_format:
                # OpenAI/OpenRouter format: choices[0].message.content
                if "choices" not in result or not result["choices"]:
                    raise ValueError("Empty response from API")

                message = result["choices"][0].get("message", {})
                content = message.get("content", "")
                if not content:
                    raise ValueError(f"No content in response: {result}")
                return content
            else:
                # Anthropic format: content[0].text
                if "content" not in result or not result["content"]:
                    raise ValueError("Empty response from API")

                content_block = result["content"][0]
                if "text" in content_block:
                    return content_block["text"]
                else:
                    raise ValueError(f"Unexpected response format: {result}")

        except requests.exceptions.Timeout:
            logger.error(f"API request timed out after {self.timeout_seconds}s")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {type(e).__name__}: {str(e)}")
            logger.error(f"API details - url: {api_url}, model: {self.api_model}")
            raise
        except Exception as e:
            logger.error(f"API call failed: {type(e).__name__}: {str(e)}")
            logger.error(f"API details - url: {api_url}, model: {self.api_model}")
            raise

    def _parse_response(self, response: str) -> Dict[str, str]:
        """Parse JSON (plain or markdown-wrapped) into action and reasoning."""
        cleaned = response.strip()
        if not cleaned:
            raise ValueError("Empty response from Claude")

        block_match = re.search(r"```(?:json)?\s*(.*?)```", cleaned, re.DOTALL)
        if block_match:
            cleaned = block_match.group(1).strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            heuristic = self._parse_freeform_response(cleaned)
            if heuristic is not None:
                logger.debug("Heuristic fallback produced action '%s'", heuristic["action"])
                return heuristic
            logger.error("Failed to parse Claude response: %s", cleaned)
            raise ValueError("Claude response is not valid JSON")

        if not isinstance(data, dict):
            raise ValueError("Claude response JSON must be an object")

        if "action" not in data:
            raise ValueError("Claude response missing required 'action'")

        action = str(data["action"]).strip()
        reasoning = str(data.get("reasoning", "")).strip() or "No reasoning provided."

        return {"action": action, "reasoning": reasoning}

    def _parse_freeform_response(self, text: str) -> Dict[str, str] | None:
        """Attempt to infer an action from a freeform text response."""
        lower = text.lower()

        heuristics = [
            (("toggle", "safemode"), "!"),
            (("close", "door"), "c"),
            (("open", "door"), "o"),
            (("look around",), ";"),
            (("look",), ";"),
            (("examine",), "e"),
            (("inventory",), "i"),
            (("status",), "@"),
            (("sleep",), "$"),
            (("rest",), "."),
            (("wait",), "."),
            (("drop",), "d"),
            (("pick up",), "g"),
            (("pickup",), "g"),
            (("grab",), "g"),
            (("drink",), "E"),
            (("eat",), "E"),
            (("wield",), "w"),
            (("fire",), "f"),
        ]

        direction_keywords = {
            "north": "k",
            "south": "j",
            "west": "h",
            "east": "l",
            "northwest": "y",
            "northeast": "u",
            "southwest": "b",
            "southeast": "n",
            "up": "k",
            "down": "j",
        }

        tokens = set(re.findall(r"[a-z]+", lower))

        def contains_all(words: tuple[str, ...]) -> bool:
            for word in words:
                parts = word.split()
                if not all(part in tokens for part in parts):
                    return False
            return True

        for keywords, action in heuristics:
            if contains_all(keywords):
                return {"action": action, "reasoning": text.strip()}

        for keyword, action in direction_keywords.items():
            if keyword in tokens:
                return {"action": action, "reasoning": text.strip()}

        return None

    def validate_action(self, action: str, knowledge_base: "KnowledgeBase") -> bool:
        """Return True if action exists in the knowledge base keybindings."""
        if not action or not isinstance(action, str):
            return False

        valid_keys = self._load_valid_keys(knowledge_base)
        if not valid_keys:
            logger.debug("No keybinding data available; accepting action '%s'", action)
            return True

        if action in valid_keys:
            return True

        # Allow printable single-character actions even if not explicitly in the knowledge base.
        if len(action) == 1 and action.isprintable():
            logger.debug("Allowing unknown printable action '%s'", action)
            return True

        normalized = action.strip().lower()
        if normalized in {"esc", "escape"}:
            return True
        if normalized in {"return", "enter"}:
            return True

        logger.warning("Invalid keypress suggested: %s", action)
        return False

    def _load_valid_keys(self, knowledge_base: "KnowledgeBase") -> Set[str]:
        """Load and cache the set of valid keypresses from knowledge base."""
        keybindings_path = Path(knowledge_base.knowledge_path) / "keybindings" / "cdda_controls.json"
        if keybindings_path in self._key_cache:
            return self._key_cache[keybindings_path]

        try:
            with keybindings_path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
        except FileNotFoundError:
            logger.error("Keybindings file not found: %s", keybindings_path)
            self._key_cache[keybindings_path] = set()
            return set()
        except json.JSONDecodeError as exc:
            logger.error("Keybindings file invalid JSON: %s", exc)
            self._key_cache[keybindings_path] = set()
            return set()

        details = payload.get("details", {})
        bindings = details.get("keybindings", [])
        # Cache keybinding set to avoid repeated disk reads on subsequent validations.
        keys = {
            str(entry.get("key")).strip()
            for entry in bindings
            if isinstance(entry, dict) and entry.get("key")
        }
        self._key_cache[keybindings_path] = keys
        return keys

    @staticmethod
    def _format_field(value: object) -> str:
        return "Unknown" if value is None else str(value)

    @staticmethod
    def _format_ui(state: GameState) -> str:
        if not state.ui_state:
            return "Normal gameplay"

        title = state.ui_title or state.ui_state
        if state.ui_options:
            preview = ", ".join(state.ui_options[:6])
            if len(state.ui_options) > 6:
                preview += ", …"
        else:
            preview = "No explicit options"

        return f"{title} [{preview}]"

    @staticmethod
    def _describe_ui_state(ui_state: str | None) -> str:
        if not ui_state:
            return "Normal gameplay"
        descriptions = {
            "inventory_organization": "Inventory Organization menu open (select items with number keys, ENTER to confirm, ESC to exit)",
            "pickup_menu": "Pickup menu open (toggle items with number keys, ENTER to confirm)",
            "advanced_inventory": "Advanced inventory screen active",
        }
        return descriptions.get(ui_state, ui_state)

    MAX_COLLECTION_ITEMS = 12
    MAX_COLLECTION_ITEM_LENGTH = 80

    @classmethod
    def _format_collection(cls, items: Iterable[str]) -> str:
        sequence = [str(item).strip() for item in items if item and str(item).strip()]
        if not sequence:
            return "None"

        total = len(sequence)
        trimmed: list[str] = []
        for entry in sequence[: cls.MAX_COLLECTION_ITEMS]:
            if len(entry) > cls.MAX_COLLECTION_ITEM_LENGTH:
                trimmed.append(entry[: cls.MAX_COLLECTION_ITEM_LENGTH - 1] + "…")
            else:
                trimmed.append(entry)

        if total > cls.MAX_COLLECTION_ITEMS:
            trimmed.append(f"... (+{total - cls.MAX_COLLECTION_ITEMS} more)")

        return "; ".join(trimmed)

    @staticmethod
    def _format_world_time(world_minutes: int) -> str:
        if world_minutes is None:
            return "Unknown"
        days, remainder = divmod(int(world_minutes), 1440)
        hours, minutes = divmod(remainder, 60)
        return f"{days}d {hours:02d}h {minutes:02d}m"
