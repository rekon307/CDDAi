from __future__ import annotations

import json
import logging
import os
import shutil
import time
from pathlib import Path

import pytest

from src.cddai.perception.json_reader import JSONReader

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "sample_json"


def _setup_save_fixture(tmp_path: Path, filename: str = "default.sav", world_name: str | None = "testworld") -> Path:
    save_dir = tmp_path / "save"
    if world_name:
        save_dir = save_dir / world_name
    save_dir.mkdir(parents=True, exist_ok=True)
    target = save_dir / filename
    shutil.copy(FIXTURE_DIR / "save_file_day1.json", target)
    return target


def _setup_item_fixture(tmp_path: Path, corrupted: bool = False) -> None:
    # Story 0.1: Fixtures updated to match new JSONReader path structure
    # JSONReader expects cdda_data_path to point to data directory, so no "data/" prefix needed
    items_dir = tmp_path / "json" / "items"
    items_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(FIXTURE_DIR / "item_water_clean.json", items_dir / "liquids.json")
    if corrupted:
        shutil.copy(FIXTURE_DIR / "corrupted.json", items_dir / "broken.json")


def _setup_recipe_fixture(tmp_path: Path, corrupted: bool = False) -> None:
    # Story 0.1: Fixtures updated to match new JSONReader path structure
    recipes_dir = tmp_path / "json" / "recipes" / "weapons"
    recipes_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(FIXTURE_DIR / "recipe_stone_knife.json", recipes_dir / "stone_knife.json")
    if corrupted:
        shutil.copy(FIXTURE_DIR / "corrupted.json", recipes_dir / "broken.json")


def test_read_save_file_success(tmp_path: Path) -> None:
    _setup_save_fixture(tmp_path, world_name="world_alpha")
    reader = JSONReader(tmp_path)

    result = reader.read_save_file()

    assert result["health"]["head"] == 80
    assert result["thirst"] == 340
    assert result["world_time"] == 480
    assert isinstance(result["inventory"], list)


def test_read_save_file_prefers_latest_world_save(tmp_path: Path) -> None:
    old_path = _setup_save_fixture(tmp_path, world_name="world_old")
    os.utime(old_path, (0, 0))

    world_new_dir = tmp_path / "save" / "world_new"
    world_new_dir.mkdir(parents=True, exist_ok=True)
    new_path = world_new_dir / "default.sav"
    with new_path.open("w", encoding="utf-8") as handle:
        json.dump(
            {
                "health": {"head": 70, "torso": 95},
                "thirst": 150,
                "hunger": 10,
                "fatigue": 5,
                "morale": -5,
                "inventory": [{"id": "test_item"}],
                "skills": {"survival": 3},
                "world_time": 960,
            },
            handle,
        )
    os.utime(new_path, (time.time(), time.time()))

    reader = JSONReader(tmp_path)

    result = reader.read_save_file()

    assert result["thirst"] == 150
    assert result["health"]["head"] == 70
    assert result["inventory"][0]["id"] == "test_item"


def test_read_save_file_missing_fields_apply_defaults(tmp_path: Path) -> None:
    save_dir = tmp_path / "save" / "fallback_world"
    save_dir.mkdir(parents=True, exist_ok=True)
    with (save_dir / "default.sav").open("w", encoding="utf-8") as handle:
        json.dump({"health": {"head": 65}, "skills": {"fabrication": 1}}, handle)

    reader = JSONReader(tmp_path)

    result = reader.read_save_file()

    assert result["thirst"] == 0
    assert result["hunger"] == 0
    assert result["morale"] == 0
    assert result["inventory"] == []
    assert result["skills"]["fabrication"] == 1
    assert result["health"]["torso"] == 100
    assert result["health"]["head"] == 65


def test_read_save_file_missing_returns_empty_dict(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    reader = JSONReader(tmp_path)

    with caplog.at_level(logging.WARNING):
        result = reader.read_save_file("nonexistent")

    assert result == {}
    assert "Save file not found" in caplog.text


def test_read_save_file_corrupted_raises_value_error(tmp_path: Path) -> None:
    save_dir = tmp_path / "save"
    save_dir.mkdir(parents=True, exist_ok=True)
    (save_dir / "default.sav").write_text('{"invalid": true', encoding="utf-8")
    reader = JSONReader(tmp_path)

    with pytest.raises(ValueError) as excinfo:
        reader.read_save_file()

    assert "Corrupted save file" in str(excinfo.value)


def test_get_item_definition_reads_disk_then_uses_cache(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _setup_item_fixture(tmp_path, corrupted=True)
    reader = JSONReader(tmp_path)

    with caplog.at_level(logging.DEBUG):
        item = reader.get_item_definition("water_clean")

    assert item is not None
    assert item["id"] == "water_clean"
    assert any("Cache miss for item" in record.message for record in caplog.records)
    assert any("Skipping corrupted item definition file" in record.message for record in caplog.records)

    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        cached_item = reader.get_item_definition("water_clean")

    assert cached_item is item
    assert all("Cache miss for item" not in record.message for record in caplog.records)


def test_get_item_definition_returns_none_and_caches_miss(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _setup_item_fixture(tmp_path)
    reader = JSONReader(tmp_path)

    with caplog.at_level(logging.DEBUG):
        result = reader.get_item_definition("unknown_item")

    assert result is None
    assert "Item not found" in caplog.text

    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        result_again = reader.get_item_definition("unknown_item")

    assert result_again is None
    assert "Cache miss for item" not in caplog.text


def test_get_recipe_reads_disk_then_uses_cache(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _setup_recipe_fixture(tmp_path, corrupted=True)
    reader = JSONReader(tmp_path)

    with caplog.at_level(logging.DEBUG):
        recipe = reader.get_recipe("stone_knife")

    assert recipe is not None
    assert recipe["result"] == "stone_knife"
    assert any("Cache miss for recipe" in record.message for record in caplog.records)
    assert any("Skipping corrupted recipe file" in record.message for record in caplog.records)

    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        cached_recipe = reader.get_recipe("stone_knife")

    assert cached_recipe is recipe
    assert all("Cache miss for recipe" not in record.message for record in caplog.records)


def test_get_recipe_returns_none_and_caches_miss(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _setup_recipe_fixture(tmp_path)
    reader = JSONReader(tmp_path)

    with caplog.at_level(logging.DEBUG):
        result = reader.get_recipe("impossible_recipe")

    assert result is None
    assert "Recipe not found" in caplog.text

    caplog.clear()
    with caplog.at_level(logging.DEBUG):
        result_again = reader.get_recipe("impossible_recipe")

    assert result_again is None
    assert "Cache miss for recipe" not in caplog.text
