# Quick Start: Testing with Claude Code

## Run the Test

```bash
python tests/validation/run_with_claude_code.py --max-turns 100 --goal "survive 3 days"
```

## When Prompted for a Decision

1. **Read the game state** shown in console
2. **Ask Claude Code**: "What action should the AI take?"
3. **Claude creates decision file**:
   ```bash
   echo '{"action": "e", "reasoning": "..."}' > /tmp/cdda_decision.json
   ```
4. **Script continues automatically**

## Full Instructions

See: `docs/stories/HOW_TO_TEST_WITH_CLAUDE_CODE.md`

---

**System Status**: ✅ All 151 tests pass | ✅ CDDA integration working | ✅ Ready for testing
