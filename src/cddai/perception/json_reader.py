from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from cddai import config

logger = logging.getLogger(__name__)

DEFAULT_BODY_PART_HEALTH: Dict[str, int] = {
    "head": 100,
    "torso": 100,
    "left_arm": 100,
    "right_arm": 100,
    "left_leg": 100,
    "right_leg": 100,
}


class JSONReader:
    """Access CDDA JSON data files for perception layer components."""

    def __init__(self, cdda_data_path: Path | None = None) -> None:
        # Story 0.1: Use config default if no path provided (AC#3, AC#6)
        if cdda_data_path is None:
            try:
                self.cdda_data_path = config.get_cdda_data_dir()
            except FileNotFoundError as exc:
                raise FileNotFoundError(
                    "CDDA data directory not found. Run: python scripts/setup_cdda.py"
                ) from exc
        else:
            self.cdda_data_path = Path(cdda_data_path)
        self.cache: Dict[str, Any] = {}
        self._save_warning_emitted = False

    def read_save_file(self, character_name: str = "default") -> Dict[str, Any]:
        """Read current character save file and extract key stats."""
        save_path = self._resolve_save_path(character_name)

        if save_path is None:
            if not self._save_warning_emitted:
                logger.debug(
                    "Save file not found for character '%s' under %s",
                    character_name,
                    self.cdda_data_path / "save",
                )
                self._save_warning_emitted = True
            return {}

        try:
            with save_path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
        except FileNotFoundError:
            if not self._save_warning_emitted:
                logger.debug("Save file not found during read: %s", save_path)
                self._save_warning_emitted = True
            return {}
        except json.JSONDecodeError as exc:
            raise ValueError(f"Corrupted save file: {save_path}") from exc

        health_data = self._merge_health_stats(data.get("health"))
        result = {
            "health": health_data,
            "thirst": data.get("thirst", 0),
            "hunger": data.get("hunger", 0),
            "fatigue": data.get("fatigue", 0),
            "morale": data.get("morale", 0),
            "inventory": data.get("inventory") or [],
            "skills": data.get("skills") or {},
            "world_time": data.get("world_time", 0),
        }

        logger.debug(
            "Loaded save file '%s' for character '%s' with keys: %s",
            save_path,
            character_name,
            ", ".join(sorted(result.keys())),
        )

        return result

    def get_item_definition(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Return item definition for the given item id."""
        cache_key = f"item_{item_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        logger.debug("Cache miss for item '%s'; loading from disk", item_id)

        items_root = self.cdda_data_path / "json" / "items"
        if not items_root.exists():
            logger.debug("Items directory not found: %s", items_root)
            self.cache[cache_key] = None
            return None

        for json_path in sorted(items_root.rglob("*.json")):
            try:
                with json_path.open("r", encoding="utf-8") as handle:
                    contents = json.load(handle)
            except FileNotFoundError:
                continue
            except json.JSONDecodeError as exc:
                logger.warning("Skipping corrupted item definition file %s: %s", json_path, exc)
                continue

            records = contents if isinstance(contents, list) else [contents]
            for record in records:
                if not isinstance(record, dict):
                    continue
                if record.get("id") == item_id:
                    self.cache[cache_key] = record
                    logger.debug("Loaded item '%s' from %s", item_id, json_path)
                    return record

        logger.debug("Item not found: %s", item_id)
        self.cache[cache_key] = None
        return None

    def get_recipe(self, recipe_id: str) -> Optional[Dict[str, Any]]:
        """Return recipe details for the given recipe id."""
        cache_key = f"recipe_{recipe_id}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        logger.debug("Cache miss for recipe '%s'; loading from disk", recipe_id)

        recipes_root = self.cdda_data_path / "json" / "recipes"
        if not recipes_root.exists():
            logger.debug("Recipes directory not found: %s", recipes_root)
            self.cache[cache_key] = None
            return None

        for json_path in sorted(recipes_root.rglob("*.json")):
            try:
                with json_path.open("r", encoding="utf-8") as handle:
                    contents = json.load(handle)
            except FileNotFoundError:
                continue
            except json.JSONDecodeError as exc:
                logger.warning("Skipping corrupted recipe file %s: %s", json_path, exc)
                continue

            records = contents if isinstance(contents, list) else [contents]
            for record in records:
                if not isinstance(record, dict):
                    continue
                if record.get("result") == recipe_id:
                    self.cache[cache_key] = record
                    logger.debug("Loaded recipe '%s' from %s", recipe_id, json_path)
                    return record

        logger.debug("Recipe not found: %s", recipe_id)
        self.cache[cache_key] = None
        return None

    def _resolve_save_path(self, character_name: str) -> Optional[Path]:
        """Return the most recent save file path for the given character."""
        save_root = self.cdda_data_path / "save"
        if not save_root.exists():
            return None

        direct_path = save_root / f"{character_name}.sav"
        candidates = []
        if direct_path.exists():
            candidates.append(direct_path)

        for world_dir in save_root.iterdir():
            if not world_dir.is_dir():
                continue
            candidate = world_dir / f"{character_name}.sav"
            if candidate.exists():
                candidates.append(candidate)

        if not candidates:
            return None

        candidates.sort(key=lambda path: path.stat().st_mtime, reverse=True)
        return candidates[0]

    def _merge_health_stats(self, health_value: Any) -> Dict[str, Any]:
        """Fill in default health values while preserving provided stats."""
        merged: Dict[str, Any] = DEFAULT_BODY_PART_HEALTH.copy()

        if isinstance(health_value, dict):
            merged.update(health_value)
        elif isinstance(health_value, (int, float)):
            for key in merged:
                merged[key] = health_value

        return merged
