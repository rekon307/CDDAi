import json
from pathlib import Path

KB_ROOT = Path(__file__).resolve().parents[2] / "data" / "knowledge_base"


def load_json(relative):
    with open(KB_ROOT / relative, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_text(relative):
    return (KB_ROOT / relative).read_text(encoding="utf-8")


def test_stone_axe_components():
    recipes = load_json("recipes/early_game_crafting.json")["details"]["recipes"]
    primitive_axe = next(r for r in recipes if r["result"] == "primitive_axe")
    component_sets = [{opt["item_id"] for opt in group} for group in primitive_axe["components"]]
    flat = {item_id for group in component_sets for item_id in group}
    assert {"stick", "2x4"}.intersection(flat)
    assert {"rock_flaking", "sharp_rock", "flint"}.intersection(flat)


def test_crafting_menu_keybinding():
    keybindings = load_json("keybindings/cdda_controls.json")["details"]["keybindings"]
    craft = next(binding for binding in keybindings if binding["action"].lower().startswith("craft"))
    assert craft["key"] == "&"


def test_bleeding_treatment_documented():
    health = load_json("mechanics/health_system.json")
    injuries = health["details"]["injury_types"]
    bleeding = next(item for item in injuries if item["type"].lower() == "bleeding")
    treatments = {t.lower() for t in bleeding["treatments"]}
    assert any("bandage" in t for t in treatments)
    assert any("tourniquet" in t or "disinfect" in t for t in treatments)


def test_day_one_priorities_present():
    guide = load_text("guides/basic_survival.md").lower()
    assert "day 1 priorities" in guide
    assert "secure water" in guide
    assert "assemble basic tools" in guide


def test_clean_water_items_listed():
    water = load_json("items/water_sources.json")["details"]["items"]
    ids = {item["item_id"] for item in water}
    assert {"water_clean", "water_mineral"}.issubset(ids)


def test_examine_tile_keybinding():
    keybindings = load_json("keybindings/cdda_controls.json")["details"]["keybindings"]
    examine = next(binding for binding in keybindings if binding["action"].lower().startswith("examine nearby"))
    assert examine["key"] == "e"


def test_thirst_critical_signs_documented():
    thirst = load_json("mechanics/thirst_system.json")
    levels = thirst["details"]["level_progression"]
    dehydrated = next(level for level in levels if level["level"].lower() == "dehydrated")
    effects = " ".join(dehydrated["effects"]).lower()
    assert "health" in effects
    assert "speed" in effects


def test_pickup_keybinding():
    keybindings = load_json("keybindings/cdda_controls.json")["details"]["keybindings"]
    pickup = next(binding for binding in keybindings if binding["action"].lower().startswith("pick up"))
    assert pickup["key"].lower() == "g"


def test_wooden_spear_tools_required():
    recipes = load_json("recipes/early_game_crafting.json")["details"]["recipes"]
    spear = next(r for r in recipes if r["result"] == "spear_wood")
    qualities = {q["id"]: q["level"] for q in spear["tools_required"]["qualities"]}
    assert qualities.get("CUT", 0) >= 2
    tool_groups = spear["tools_required"].get("tools", [])
    if tool_groups:
        tool_ids = {opt["item_id"] for group in tool_groups for opt in group if opt.get("item_id")}
        assert "fire" in tool_ids


def test_starving_signs_documented():
    hunger = load_json("mechanics/hunger_system.json")
    stages = hunger["details"]["level_progression"]
    starving = next(stage for stage in stages if stage["level"].lower() == "starving")
    effects = " ".join(starving["effects"]).lower()
    assert "health" in effects or "stat" in effects
    assert "stat" in effects


def test_temperature_mechanics_present():
    temperature = load_json("mechanics/temperature_system.json")
    levels = {entry["level"].lower() for entry in temperature["details"]["level_progression"]}
    assert "comfortable" in levels
    assert any("frostbite" in level for level in levels)
    mitigation = temperature["details"]["mitigation"]
    assert "cold" in mitigation and mitigation["cold"]
    assert "heat" in mitigation and mitigation["heat"]


def test_keybindings_count_remains_414():
    keybindings = load_json("keybindings/cdda_controls.json")["details"]["keybindings"]
    assert len(keybindings) == 414
