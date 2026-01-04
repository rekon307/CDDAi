"""Quick example of querying the CDDA knowledge base artifacts.

Run `python docs/examples/knowledge_query_example.py` from the project root
to see how recipes, keybindings, and mechanics data can be accessed. The
script intentionally mirrors the validation checks executed in
`tests/validation/test_knowledge_quality.py`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

PROJECT_ROOT = Path(__file__).resolve().parents[2]
KB_ROOT = PROJECT_ROOT / "data" / "knowledge_base"


def load_json(relative: str) -> dict:
    with open(KB_ROOT / relative, "r", encoding="utf-8") as handle:
        return json.load(handle)


def find_recipe(result_id: str) -> Optional[dict]:
    recipes = load_json("recipes/early_game_crafting.json")["details"]["recipes"]
    return next((recipe for recipe in recipes if recipe["result"] == result_id), None)


def find_keybinding(action_substring: str) -> Optional[dict]:
    entries = load_json("keybindings/cdda_controls.json")["details"]["keybindings"]
    lowered = action_substring.lower()
    return next((entry for entry in entries if lowered in entry["action"].lower()), None)


def thirst_summary(level: str) -> Optional[dict]:
    details = load_json("mechanics/thirst_system.json")["details"]["level_progression"]
    return next((entry for entry in details if entry["level"].lower() == level.lower()), None)


def describe_stone_axe() -> None:
    recipe = find_recipe("primitive_axe")
    if not recipe:
        print("Stone axe recipe not found")
        return
    components: List[str] = []
    for group in recipe["components"]:
        options = "/".join(f"{opt['display_name']} x{opt['count']}" for opt in group)
        components.append(options)
    print("Stone axe requires:", " + ".join(components))


def show_keybindings() -> None:
    craft = find_keybinding("craft")
    examine = find_keybinding("examine nearby")
    pickup = find_keybinding("pick up")
    print(f"Craft menu key: {craft['key']} ({craft['action']})")
    print(f"Examine key: {examine['key']} ({examine['action']})")
    print(f"Pickup key: {pickup['key']} ({pickup['action']})")


def show_thirst_warnings() -> None:
    dehydrated = thirst_summary("Dehydrated")
    if not dehydrated:
        print("Dehydrated level not documented")
        return
    effects = ", ".join(dehydrated["effects"])
    print(f"Dehydrated penalties: {effects}")


def main() -> None:
    describe_stone_axe()
    show_keybindings()
    show_thirst_warnings()


if __name__ == "__main__":
    main()
