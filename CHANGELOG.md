# Changelog

All notable changes to the CDDAi project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [2.2.0] - 2025-10-14

### Fixed

- **Screen Capture Timing**: Increased `_CHECK_INTERVAL_SECONDS` from 10ms to 100ms in `screen_capture.py:19` to match CDDA's output rate, fixing frozen screen buffer issues
- **Menu Detection Priority**: Reordered menu state detection in `menu_navigator.py:96-113` to check world_selection and character_creation before main_menu, resolving state misidentification when menu bar text overlaps
- **Character Screen Detection**: Enhanced character creation detection patterns in `menu_navigator.py:102-107` to include "play now", "custom character", "random character", and "preset character" keywords
- **Navigation Loop Timing**: Increased main navigation loop delay from 1.0s to 2.5s in `menu_navigator.py:77` to account for screen capture overhead (~0.6s) and give CDDA sufficient time to process keypresses
- **Character Navigation Keys**: Updated character menu navigation in `menu_navigator.py:198` from incorrect key sequence to proper arrow-based navigation: ["Down Arrow", "Down Arrow", "\n", "\n"]
- **Initialization Wait Time**: Increased CDDA initialization wait from 2s to 7s in `menu_navigator.py:268` for reliable menu rendering on game startup
- **Unknown State Handling**: Improved fallback navigation logic in `menu_navigator.py:228-249` to handle confirmation dialogs and continue prompts

### Added

- **Diagnostic Tools**: Created `tests/validation/compare_screens.py` to compare screen content before/after keypresses for debugging menu state transitions
- **Screen Buffer Tests**: Added `tests/validation/test_screen_buffer_fix.py` to validate screen capture buffer update behavior
- **Debug Utilities**: Created `tests/validation/debug_screen_content.py` for capturing and analyzing raw/clean/stripped screen content

### Changed

- Menu detection now prioritizes more specific screens (world_selection, character_creation) before generic ones (main_menu)
- Navigation loop provides more robust timing guarantees for CDDA's rendering cycle

## [2.1.0] - 2025-10-12

### Added

- Initial Story 2.1 implementation: Knowledge Base infrastructure and CDDA controls reference
- Comprehensive CDDA mechanics dossiers (thirst, hunger, health, fatigue, morale)
- Full keyboard control reference in `data/knowledge_base/keybindings/cdda_controls.json`
- Early-game item datasets (water, food, tools, crafting materials)
- Primitive crafting recipes with validated component cross-links
- Survival guides covering fundamentals, strategy, and combat tactics
- Knowledge base validation suite and automation artifacts

## [0.1.0] - Earlier

### Added

- Initial project setup with pexpect-based CDDA terminal control
- JSON-based perception system for game state reading
- Basic screen capture and state composition
- Terminal controller with keypress sending capability
- Integration tests for CDDA launch and basic interaction
