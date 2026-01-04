"""Knowledge retrieval with caching and baseline inclusion."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, Iterable, List

logger = logging.getLogger(__name__)


class KnowledgeBase:
    """Loads knowledge artifacts based on context tags."""

    MAX_TAGS = 8
    MAX_KNOWLEDGE_CHARS = 160_000  # ~40K tokens at 4 chars/token
    FALLBACK_TAG = "general_survival"

    _TAG_TO_FILES: Dict[str, List[str]] = {
        "thirst_mechanics": ["mechanics/thirst_system.json"],
        "hunger_mechanics": ["mechanics/hunger_system.json"],
        "water_sources": ["items/water_sources.json"],
        "food_sources": ["items/food_items.json"],
        "crafting": ["recipes/early_game_crafting.json"],
        "combat_tactics": ["guides/combat_tactics.md"],
        "healing": ["mechanics/health_system.json"],
        "item_identification": ["items/tools_basic.json"],
        "menu_navigation": ["guides/menu_navigation.md"],
        "general_survival": ["guides/early_game_strategy.md"],
    }

    def __init__(self, knowledge_path: Path) -> None:
        self.knowledge_path = Path(knowledge_path)
        self._cache: Dict[str, str] = {}
        self._baseline_cache: str | None = None

    def load_knowledge(self, tags: Iterable[str]) -> str:
        """
        Load formatted knowledge for the provided tags.

        Baseline knowledge is always included. Results are cached by the
        sorted tag combination to avoid repeated file I/O.
        """
        normalized_tags = self._normalise_tags(tags)
        if not normalized_tags:
            normalized_tags = [self.FALLBACK_TAG]

        cache_key = "|".join(sorted(normalized_tags))
        if cache_key in self._cache:
            logger.debug("Knowledge cache hit for %s", cache_key)
            return self._cache[cache_key]

        logger.debug("Knowledge cache miss for %s", cache_key)
        baseline = self._load_baseline_knowledge()
        parts = [baseline] if baseline else []
        total_chars = len(baseline)

        for tag in normalized_tags:
            content = self._load_knowledge_for_tag(tag)
            if not content:
                continue

            if total_chars + len(content) > self.MAX_KNOWLEDGE_CHARS:
                logger.info("Knowledge length limit reached; skipping remaining tags")
                break

            formatted = f"## {tag.replace('_', ' ').title()}\n{content}"
            parts.append(formatted)
            total_chars += len(content)

        compiled = "\n\n".join(part for part in parts if part).strip()
        self._cache[cache_key] = compiled
        return compiled

    def get_keybinding(self, action: str) -> str:
        """Return the keybinding for a given action, if known."""
        keybindings_file = self.knowledge_path / "keybindings" / "cdda_controls.json"
        if not keybindings_file.exists():
            logger.warning("Keybindings file not found: %s", keybindings_file)
            return ""

        with open(keybindings_file, "r", encoding="utf-8") as handle:
            data = json.load(handle)

        action_lower = action.lower()
        for binding in data.get("details", {}).get("keybindings", []):
            if action_lower in binding.get("action", "").lower():
                return binding.get("key", "")

        logger.warning("Keybinding not found for action: %s", action)
        return ""

    def _load_baseline_knowledge(self) -> str:
        """Load always-available baseline knowledge."""
        if self._baseline_cache is not None:
            return self._baseline_cache

        parts: List[str] = []

        keybindings_file = self.knowledge_path / "keybindings" / "cdda_controls.json"
        if keybindings_file.exists():
            with open(keybindings_file, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            formatted = ["KEYBINDINGS:"]
            for binding in data.get("details", {}).get("keybindings", []):
                key = binding.get("key", "?")
                action = binding.get("action", "Unknown action")
                formatted.append(f"  {key}: {action}")
            parts.append("\n".join(formatted))
        else:
            logger.warning("Baseline keybindings file missing: %s", keybindings_file)

        survival_file = self.knowledge_path / "guides" / "basic_survival.md"
        if survival_file.exists():
            survival_content = survival_file.read_text(encoding="utf-8").strip()
            parts.append(f"BASIC SURVIVAL:\n{survival_content}")
        else:
            logger.warning("Baseline survival guide missing: %s", survival_file)

        self._baseline_cache = "\n\n".join(parts).strip()
        return self._baseline_cache

    def _load_knowledge_for_tag(self, tag: str) -> str:
        """Load and format knowledge entries for a single tag."""
        knowledge_parts: List[str] = []
        for relative_path in self._TAG_TO_FILES.get(tag, []):
            file_path = self.knowledge_path / relative_path
            if not file_path.exists():
                logger.warning("Knowledge file not found for tag %s: %s", tag, file_path)
                continue

            if file_path.suffix == ".json":
                with open(file_path, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
                knowledge_parts.append(self._format_json_knowledge(data))
            else:
                knowledge_parts.append(file_path.read_text(encoding="utf-8").strip())

        return "\n\n".join(knowledge_parts).strip()

    @staticmethod
    def _format_json_knowledge(data: Dict[str, Any]) -> str:
        """Convert JSON knowledge entries into readable text."""
        topic = data.get("topic", "Unknown Topic")
        summary = data.get("summary", "")
        details = data.get("details", {})

        lines = [f"{topic.upper()}:", summary.strip()]
        for key, value in details.items():
            lines.append(f"\n{key.replace('_', ' ').title()}:")
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        pretty = ", ".join(f"{k}: {v}" for k, v in item.items())
                        lines.append(f"  - {pretty}")
                    else:
                        lines.append(f"  - {item}")
            elif isinstance(value, dict):
                pretty = ", ".join(f"{k}: {v}" for k, v in value.items())
                lines.append(f"  {pretty}")
            else:
                lines.append(f"  {value}")

        return "\n".join(filter(None, lines)).strip()

    def _normalise_tags(self, tags: Iterable[str]) -> List[str]:
        seen = set()
        ordered: List[str] = []
        for tag in tags or []:
            if not tag:
                continue
            normalised = str(tag).strip()
            if not normalised:
                continue
            if normalised not in seen:
                seen.add(normalised)
                ordered.append(normalised)
            if len(ordered) >= self.MAX_TAGS:
                break
        return ordered
