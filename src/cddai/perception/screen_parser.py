"""Parse ASCII screen output from CDDA into structured dictionaries."""

from __future__ import annotations

import logging
import re
from typing import Dict, List, Sequence

logger = logging.getLogger(__name__)

_ANSI_ESCAPE_RE = re.compile(
    r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~]|\([0-9A-Za-z]{1,3}|\)[0-9A-Za-z]{1,3})"
)
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0B-\x1F\x7F]")

_BODY_PART_PATTERN = re.compile(
    r"(?P<part>Head|Torso|L Arm|R Arm|L Leg|R Leg)"
    r"[^0-9\n]*(?P<current>\d+)\s*/\s*(?P<maximum>\d+)",
    re.IGNORECASE,
)
_ALT_HEALTH_PATTERN = re.compile(r"HP:\s*(?P<current>\d+)\s*/\s*(?P<maximum>\d+)", re.IGNORECASE)

_STAT_PATTERNS = {
    "morale": re.compile(r"\bMorale[:\s]\s*(?P<value>-?\d+)", re.IGNORECASE),
    "location": re.compile(
        r"\b(?:Place|Location)[:\s]\s*(?P<value>[A-Za-z0-9' \-(),]+)",
        re.IGNORECASE,
    ),
}

_BODY_PART_BAR_PATTERN = re.compile(
    r"^(?P<part>Head|Torso|L Arm|R Arm|L Leg|R Leg)\s*[:\-]?\s*(?P<bars>[\|\#\^\+\=._-]+)$",
    re.IGNORECASE,
)

_BODY_PART_NAME_PATTERN = re.compile(r"^(Head|Torso|L Arm|R Arm|L Leg|R Leg)$", re.IGNORECASE)

_BAR_CONTROL_SEQUENCE_RE = re.compile(r"\([0-9A-Za-z]{1,3}\(B")
_STATUS_BAR_ALLOWED = set("#+=-_.*^'\"`~|")

_ITEM_LINE_PATTERNS: Sequence[re.Pattern[str]] = (
    re.compile(r"You see here[: ]+(?P<items>.+)", re.IGNORECASE),
    re.compile(r"There is (?P<items>.+?) here", re.IGNORECASE),
    re.compile(r"Nearby(?: items)?[: ]+(?P<items>.+)", re.IGNORECASE),
)

_THREAT_PATTERN = re.compile(
    r"\b("
    r"zombie(?: [a-z]+)?|feral (?:human|zombie)|giant [a-z ]+|"
    r"spider|bear|moose|wolf|dog|ant|triffid|mi-go|robot|turret|brute|crawler|skeletal|fungus|wasp"
    r")\b",
    re.IGNORECASE,
)

_THREAT_TERMINALS = {
    "zombie",
    "zombies",
    "dog",
    "wolf",
    "bear",
    "moose",
    "rat",
    "spider",
    "ant",
    "turret",
    "robot",
    "soldier",
    "brute",
    "runner",
    "crawler",
    "ghoul",
    "child",
    "mi-go",
    "fungus",
    "fungaloid",
    "bee",
    "wasp",
    "hulk",
    "blob",
    "shrieker",
    "tracker",
    "technician",
    "engineer",
    "grenadier",
    "hunter",
    "prowler",
    "triffid",
    "vine",
    "plant",
    "shocker",
    "grabber",
    "manhack",
    "drone",
    "sentinel",
    "shade",
    "seeker",
    "priest",
    "survivor",
}


class ScreenParser:
    """Extract structured state values from raw terminal text."""

    MAX_ANALYSIS_LINES = 160
    _MENU_OPTION_PATTERN = re.compile(r"^\s*([0-9A-Za-z@#\$\%\-\+])\s+.+")

    def parse_state(self, screen_text: str) -> Dict[str, object]:
        """Return structured values parsed from the ASCII screen."""
        if screen_text is None:
            raise ValueError("screen_text must be provided")

        normalized = self._normalize_text(screen_text)
        lines = normalized.splitlines()

        if len(lines) > self.MAX_ANALYSIS_LINES:
            lines = lines[-self.MAX_ANALYSIS_LINES :]
            normalized = "\n".join(lines)

        sidebar_stats = self._extract_sidebar_stats(lines)
        ui_state = self._detect_ui_state(normalized)

        parsed: Dict[str, object] = {
            "health": self._parse_health(lines),
            "thirst": sidebar_stats.get("thirst"),
            "hunger": sidebar_stats.get("hunger"),
            "fatigue": sidebar_stats.get("fatigue"),
            "morale": self._parse_morale(normalized, sidebar_stats),
            "location": self._extract_stat(normalized, "location"),
            "visible_items": self._parse_visible_items(lines),
            "visible_threats": self._parse_visible_threats(lines),
            "ui_state": ui_state,
            "ui_title": self._extract_ui_title(normalized, ui_state),
            "ui_options": self._extract_ui_options(normalized, ui_state),
        }

        logger.debug("Parsed screen state keys: %s", sorted(parsed.keys()))
        return parsed

    def _detect_ui_state(self, normalized_text: str) -> str | None:
        """
        Identify high-level UI states (inventory management, pickup menus, etc.).

        Returns:
            String identifier for known UI states, or None when in normal gameplay.
        """
        lower_text = normalized_text.lower()

        if "inventory organization" in lower_text or "modify pocket settings" in lower_text:
            return "inventory_organization"

        if (
            "select an item from nearby" in lower_text
            or "pick up from nearby" in lower_text
            or "pick up which items" in lower_text
        ):
            return "pickup_menu"

        if "advanced inventory management" in lower_text:
            return "advanced_inventory"

        if "are you sure you want to sleep" in lower_text or "are you sure you want to" in lower_text:
            return "confirmation_dialog"

        if (
            "contents of this item" in lower_text
            or "price:" in lower_text
            or "can be stored in" in lower_text
        ):
            return "item_description"

        if "main menu" in lower_text and "view help" in lower_text:
            return "main_menu"

        # Generic menu detection: look for consecutive option lines (e.g., "Y Yes.", "N No.")
        option_lines = [
            line for line in normalized_text.splitlines() if self._MENU_OPTION_PATTERN.match(line)
        ]
        if len(option_lines) >= 2:
            return "generic_menu"

        return None

    def _extract_ui_title(self, normalized_text: str, ui_state: str | None) -> str | None:
        if not ui_state:
            return None

        lines = [line.strip() for line in normalized_text.splitlines() if line.strip()]
        if not lines:
            return None

        lower_lines = [line.lower() for line in lines]

        if ui_state == "main_menu":
            return "Main Menu"

        if ui_state == "inventory_organization":
            for idx, line in enumerate(lower_lines):
                if "inventory organization" in line:
                    return lines[idx]
                if "modify pocket settings" in line:
                    return "Inventory Organization"
            return "Inventory Organization"

        if ui_state == "pickup_menu":
            return "Pickup Menu"

        if ui_state == "advanced_inventory":
            return "Advanced Inventory"

        if ui_state == "confirmation_dialog":
            for idx, line in enumerate(lower_lines):
                if "are you sure" in line:
                    return lines[idx]
            return "Confirmation"

        if ui_state == "item_description":
            return lines[0][:80]

        if ui_state == "generic_menu":
            return lines[0][:80]

        return None

    def _extract_ui_options(self, normalized_text: str, ui_state: str | None) -> List[str]:
        if not normalized_text:
            return []

        options: List[str] = []
        for line in normalized_text.splitlines():
            match = self._MENU_OPTION_PATTERN.match(line)
            if not match:
                continue
            key = match.group(1).strip()
            if match.lastindex and match.lastindex >= 2 and match.group(2) is not None:
                description = match.group(2).strip()
            else:
                stripped = line.strip()
                description = stripped[len(key) :].strip()
            display = f"{key} {description}" if description else key
            if display and display not in options:
                options.append(display)

        if ui_state in {"confirmation_dialog", "item_description"} and not options:
            for line in normalized_text.splitlines():
                stripped = line.strip()
                if stripped.lower() in {"y yes.", "n no.", "y yes", "n no"} and stripped not in options:
                    options.append(stripped)

        return options[:20]

    def _normalize_text(self, screen_text: str) -> str:
        cleaned = screen_text.replace("\r", "")
        cleaned = _ANSI_ESCAPE_RE.sub("", cleaned)
        cleaned = _CONTROL_CHAR_RE.sub("", cleaned)

        normalized_lines: List[str] = []
        for raw_line in cleaned.splitlines():
            line = raw_line.replace("\t", " ").rstrip()
            normalized_lines.append(line)

        return "\n".join(normalized_lines)

    def _parse_health(self, lines: Sequence[str]) -> int | None:
        values: List[float] = []

        # Numeric health patterns (rare but supported)
        for line in lines:
            for match in _BODY_PART_PATTERN.finditer(line):
                current = match.group("current")
                maximum = match.group("maximum")
                if current.isdigit() and maximum.isdigit():
                    max_value = int(maximum)
                    if max_value > 0:
                        percentage = (int(current) / max_value) * 100
                        values.append(percentage)

            for match in _ALT_HEALTH_PATTERN.finditer(line):
                current = match.group("current")
                maximum = match.group("maximum")
                if current.isdigit() and maximum.isdigit():
                    max_value = int(maximum)
                    if max_value > 0:
                        percentage = (int(current) / max_value) * 100
                        values.append(percentage)

        # Fallback: ASCII health bars (||||., etc.)
        if not values:
            for line in lines:
                segments = [segment.strip() for segment in re.split(r"\s{2,}", line) if segment.strip()]
                idx = 0
                while idx < len(segments):
                    segment = segments[idx]
                    bars: str | None = None

                    match = _BODY_PART_BAR_PATTERN.match(segment)
                    if match:
                        bars = match.group("bars").strip()
                        idx += 1
                    elif (
                        _BODY_PART_NAME_PATTERN.match(segment)
                        and idx + 1 < len(segments)
                        and re.fullmatch(r"[\|\#\^\+\=._-]+", segments[idx + 1])
                    ):
                        bars = segments[idx + 1].strip()
                        idx += 2
                    else:
                        idx += 1
                        continue

                    if not bars:
                        continue
                    total_segments = sum(1 for ch in bars if ch not in " ")
                    if total_segments == 0:
                        continue
                    filled_segments = sum(1 for ch in bars if ch in {"|", "#", "+", "=", "^", "*"})
                    percentage = (filled_segments / total_segments) * 100
                    values.append(percentage)

        if not values:
            return None

        average = sum(values) / len(values)
        return int(round(average))

    def _extract_stat(self, text: str, key: str) -> str | None:
        pattern = _STAT_PATTERNS.get(key)
        if not pattern:
            return None

        match = pattern.search(text)
        if not match:
            return None

        value = match.group("value").strip()
        if not value:
            return None

        # Normalize capitalisation for textual stats
        if key in {"thirst", "hunger", "fatigue"}:
            return value.title()
        return value

    def _parse_morale(self, text: str, sidebar_stats: Dict[str, str | int]) -> int | None:
        morale_value = sidebar_stats.get("morale")
        if morale_value is not None:
            if isinstance(morale_value, int):
                return morale_value
            try:
                return int(str(morale_value))
            except ValueError:
                logger.debug("Unable to coerce sidebar morale value: %s", morale_value)

        pattern = _STAT_PATTERNS["morale"]
        match = pattern.search(text)
        if not match:
            return None
        try:
            return int(match.group("value"))
        except ValueError:
            logger.debug("Unable to parse morale value: %s", match.group("value"))
            return None

    def _parse_visible_items(self, lines: Sequence[str]) -> List[str]:
        items: List[str] = []
        seen: set[str] = set()

        for line in lines:
            text = line.strip()
            if not text:
                continue

            for pattern in _ITEM_LINE_PATTERNS:
                match = pattern.search(text)
                if not match:
                    continue

                raw_items = self._split_entities(match.group("items"))
                for item in raw_items:
                    canonical = item.strip(" .")
                    key = canonical.lower()
                    if (
                        not canonical
                        or key in seen
                        or canonical.lower().startswith(
                            ("moving", "there is nothing", "unknown command", "saving game")
                        )
                    ):
                        continue
                    seen.add(key)
                    items.append(self._truncate_text(canonical, 80))
                break

        return items[:12]

    def _parse_visible_threats(self, lines: Sequence[str]) -> List[str]:
        threats: List[str] = []
        seen: set[str] = set()

        for line in lines:
            for match in _THREAT_PATTERN.finditer(line):
                threat = match.group(0).strip(" .,!?:;").lower()
                canonical = self._canonicalize_threat(threat)
                if not canonical or canonical in seen:
                    continue
                seen.add(canonical)
                threats.append(canonical)

        return threats[:8]

    @staticmethod
    def _split_entities(chunk: str) -> List[str]:
        # Replace conjunctions to simplify splitting; handles Oxford commas gracefully
        normalized = chunk.replace(" and ", ", ")
        parts = [part.strip() for part in normalized.split(",")]
        return [part for part in parts if part]

    @staticmethod
    def _truncate_text(text: str, max_length: int) -> str:
        if len(text) <= max_length:
            return text
        return text[: max_length - 1] + "…"

    def _extract_sidebar_stats(self, lines: Sequence[str]) -> Dict[str, str | int]:
        stats: Dict[str, str | int] = {}
        for line in lines:
            segments = [segment.strip() for segment in re.split(r"\s{2,}", line) if segment.strip()]
            for segment in segments:
                lower = segment.lower()
                if lower.startswith("thirst"):
                    value = self._extract_token_value(segment)
                    stats["thirst"] = self._normalize_status_value(value)
                elif lower.startswith("hunger"):
                    value = self._extract_token_value(segment)
                    stats["hunger"] = self._normalize_status_value(value)
                elif lower.startswith("fatigue"):
                    value = self._extract_token_value(segment)
                    stats["fatigue"] = self._normalize_status_value(value)
                elif lower.startswith("morale"):
                    raw_value = self._extract_token_value(segment)
                    stats["morale"] = self._coerce_int(raw_value)
        return stats

    @staticmethod
    def _extract_token_value(segment: str) -> str:
        if ":" in segment:
            return segment.split(":", 1)[1].strip()
        parts = segment.split(None, 1)
        if len(parts) == 2:
            return parts[1].strip()
        return ""

    @staticmethod
    def _coerce_int(value: str) -> int | str:
        try:
            return int(value)
        except (ValueError, TypeError):
            return value

    def _normalize_status_value(self, value: str) -> str | None:
        cleaned = value.strip()
        if not cleaned:
            return None

        cleaned = _BAR_CONTROL_SEQUENCE_RE.sub("", cleaned)
        cleaned = cleaned.strip()

        if not cleaned:
            return None

        if cleaned.lower() in {"unknown", "n/a", "na"}:
            return "Unknown"

        # Status bars composed of allowed characters (ignore spaces)
        candidate = cleaned.replace(" ", "")
        if candidate and all(ch in _STATUS_BAR_ALLOWED or ch == "." for ch in candidate):
            total = len(candidate)
            if total == 0:
                return cleaned
            filled = sum(1 for ch in candidate if ch != ".")
            percentage = int(round((filled / total) * 100))
            return f"{percentage}% ({cleaned})"

        return cleaned.title()

    @staticmethod
    def _canonicalize_threat(threat: str) -> str | None:
        words = threat.split()
        if not words:
            return None

        # Drop descriptive verbs/adverbs at the end of the phrase.
        while len(words) > 1 and words[-1] not in _THREAT_TERMINALS:
            words.pop()

        candidate = " ".join(words).strip()
        if not candidate:
            return None

        # Final guard: ensure last token is a known threat noun.
        last_token = candidate.split()[-1]
        if last_token not in _THREAT_TERMINALS:
            return None

        return candidate
