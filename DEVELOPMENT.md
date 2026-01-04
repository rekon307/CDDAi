# CDDAi Development Notes

## Decision Loop Architecture

```
┌──────────────┐   capture   ┌───────────────┐   parse    ┌──────────────┐
│ Terminal     │ ──────────▶ │ ScreenCapture │ ─────────▶ │ ScreenParser │
└──────────────┘             └───────────────┘            └──────────────┘
        │                          │                                 │
        │ keyboard                 │ ascii                           │
        ▼                          ▼                                 ▼
┌────────────────┐   compose   ┌──────────────┐   analyze   ┌──────────────┐
│ DecisionEngine │ ◀────────── │ StateComposer│ ◀────────── │ ContextAnalyzer│
└────────────────┘             └──────────────┘             └──────────────┘
        │                                     load knowledge       │
        │ query Claude                                            ▼
        ▼                     validate              log      ┌──────────────┐
┌──────────────┐  subprocess ┌──────────────┐ ───────────▶  │ DecisionLogger│
│ AIInterface  │ ──────────▶ │ Claude CLI   │               └──────────────┘
└──────────────┘             └──────────────┘
        │
        ▼
┌──────────────┐
│ GoalManager  │ progress + completion checks
└──────────────┘
```

The orchestrator (`DecisionEngine`) captures state, enriches it with knowledge, queries Claude via `AIInterface`, validates keypress suggestions against the knowledge base, and executes actions through `TerminalController`. Latency samples are collected per turn to enforce the <5s decision SLA, with decision outcomes persisted to JSONL via `DecisionLogger`.

## Prompt Format

`AIInterface` constructs prompts with four explicit sections:

1. **GOAL** — High-level objective supplied by `GoalManager`.
2. **STATE** — Vitals, location, items, threats, and world time sourced from the composed `GameState`.
3. **KNOWLEDGE** — Contextual guidance loaded from the knowledge base.
4. **INSTRUCTION** — Directs Claude to respond strictly with `{"action": "key", "reasoning": "explanation"}`.

Markdown-wrapped JSON blocks are stripped before parsing to guard against formatting variability.

## Example Decision Log Entry

```json
{
  "turn": 12,
  "timestamp": "2025-10-12T20:30:15.123456",
  "game_time_minutes": 480,
  "state_snapshot": {
    "health": 90,
    "thirst": "Thirsty",
    "hunger": "Hungry",
    "fatigue": "Tired",
    "morale": 2,
    "location": "Shelter",
    "visible_items": ["water bottle"],
    "visible_threats": []
  },
  "context_tags": ["general_survival"],
  "ai_reasoning": "Hydrate before venturing outside.",
  "action": "E",
  "execution_time_ms": 412
}
```

## Test Coverage

- `pytest tests/unit/test_ai_interface.py` — Prompt formatting, JSON/markdown parsing, retry logic, and action validation.
- `pytest tests/unit/test_goal_manager.py` — Survival goal tracking, vehicle detection, and progress strings.
- `pytest tests/unit/test_decision_engine.py` — Pipeline orchestration, KeyboardInterrupt handling, latency bounds, and error logging hooks.
- `pytest tests/unit/test_decision_logger.py` — JSONL persistence and error append behavior.
- `pytest tests/integration/test_decision_loop.py` — Ten-turn mock loop verifying dependency invocation sequence.

All decision loop components include docstrings and targeted inline comments for non-obvious caching and error handling flows.
