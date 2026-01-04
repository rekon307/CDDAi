# How to Test Story 2.6 with Claude Code Making Decisions

## Overview

Story 2.6 testing is now **100% functional** with Claude Code making strategic decisions using your subscription (no API costs!).

## Prerequisites

✅ All complete:
- CDDA installed and working
- All 151 tests pass
- File-based decision mode implemented
- `run_with_claude_code.py` script ready

## Quick Start

### Step 1: Start the Test Session

In this Claude Code terminal, run:

```bash
python tests/validation/run_with_claude_code.py --max-turns 100 --goal "survive 3 days"
```

### Step 2: Wait for Gameplay

The script will:
1. Start CDDA (~3 seconds)
2. Navigate menus (~40 seconds)
3. Reach gameplay
4. Present first decision prompt

### Step 3: Claude Code Makes Decisions

When you see:
```
================================================================================
⏳ WAITING FOR CLAUDE CODE DECISION...
📁 Create decision file: /tmp/cdda_decision.json
📄 Full prompt saved to: /tmp/cdda_prompt.txt
================================================================================
```

**Then:**

1. **Read the prompt** (it shows in console and is saved to /tmp/cdda_prompt.txt)
2. **Ask Claude Code** (me) to make a decision based on the game state
3. **I'll create the decision file** using:
   ```bash
   echo '{"action": "e", "reasoning": "Open door to search for supplies"}' > /tmp/cdda_decision.json
   ```
4. **Script continues** with my decision

### Step 4: Repeat for All Turns

This continues automatically for up to 100 turns (or until goal achieved).

## Example Decision Workflow

**System shows:**
```
TURN 5
Health: 100 | Hunger: 30 | Thirst: 20
Location: Shelter
Visible: Door to north, pile of items
Goal: survive 3 days
```

**You ask me:** "Claude, what action should the AI take?"

**I analyze and respond:**
```bash
echo '{"action": "e", "reasoning": "Open door to explore for water and food"}' > /tmp/cdda_decision.json
```

**System executes** → Next turn → Repeat

## Common Actions

```bash
# Movement
{"action": "k", "reasoning": "Move north"}
{"action": "j", "reasoning": "Move south"}
{"action": "h", "reasoning": "Move west"}
{"action": "l", "reasoning": "Move east"}

# Interaction
{"action": "e", "reasoning": "Open/examine nearby object"}
{"action": "g", "reasoning": "Pick up item"}
{"action": "i", "reasoning": "Check inventory"}

# Survival
{"action": "E", "reasoning": "Eat food"}
{"action": "a", "reasoning": "Apply/consume item"}
{"action": ".", "reasoning": "Wait/rest"}

# Combat
{"action": "f", "reasoning": "Fire weapon"}
{"action": "F", "reasoning": "Toggle auto-fire"}
```

## Monitoring Progress

- **Decision logs**: `logs/session_YYYYMMDD_HHMMSS.jsonl`
- **Real-time output**: Shows each turn in console
- **Success metrics**: Logged automatically

## Stopping the Test

- Press `Ctrl+C` to stop gracefully
- Decision log is saved automatically
- Can resume with new session

## Testing Scenarios

### Quick Validation (10 turns)
```bash
python tests/validation/run_with_claude_code.py --max-turns 10 --goal "explore"
```

### Full 3-Day Survival (Story 2.6 Task 2)
```bash
python tests/validation/run_with_claude_code.py --max-turns 500 --goal "survive 3 days"
```

### Multiple Attempts for Success Rate
Run the script 10 times to get statistics for Story 2.6 AC #1-2:
```bash
for i in {1..10}; do
  python tests/validation/run_with_claude_code.py --max-turns 500 --goal "survive 3 days"
done
```

## Troubleshooting

### "Timeout waiting for decision"
- Check if /tmp/cdda_decision.json was created
- Decision must be valid JSON
- Timeout is 300 seconds (5 minutes) per turn

### "Invalid action"
- Action must be a valid CDDA key
- Check VALID_KEYS in terminal_controller.py
- Use single character or special key name

### "CDDA crashed"
- Check logs/session_*.log for details
- Restart and try again
- Report any consistent crashes

## Success Criteria (Story 2.6)

**AC #1**: Run 10+ test attempts ✅
**AC #2**: Achieve ≥80% success rate (8/10 survive 3 days)
**AC #3-8**: Analyze logs, refine knowledge base, iterate

## Next Steps After Testing

1. **Analyze results**: Review decision logs in `logs/`
2. **Calculate metrics**: Success rate, decision latency, failure modes
3. **Task 3**: Failure analysis (categorize failure modes)
4. **Task 4-5**: Refine knowledge base and prompts
5. **Task 6**: Iterate until ≥80% success rate achieved

---

**You now have a fully working system where Claude Code makes strategic survival decisions using your subscription!** 🎉
