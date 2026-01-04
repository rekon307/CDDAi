# Test Run Analysis - OpenRouter API Test
**Date**: 2025-10-13 04:05-04:11
**Session**: session_20251013_040526_attempt01
**Duration**: ~6 minutes
**API**: OpenRouter (Claude Sonnet 4.5)

---

## Executive Summary

**Status**: ⚠️ **Partially Successful** - API integration working, but AI got stuck in menu loops

### Key Findings
- ✅ **API Integration**: OpenRouter connection working perfectly
- ✅ **Token Tracking**: Full cost visibility achieved
- ⚠️ **Decision Quality**: AI got stuck in menu navigation (22/28 turns pressing Esc)
- ❌ **Progress**: Did not make meaningful survival progress (stayed in menus)
- 💰 **Cost**: $1.38 for 28 turns (~$0.05/turn)

---

## Performance Metrics

### Run Statistics
- **Total Turns**: 28
- **Total Duration**: ~6 minutes
- **API Calls**: 34 (includes retries)
- **Final Game State**: Still in shelter, brute zombie detected nearby

### Token Usage
| Metric | Count | Cost |
|--------|-------|------|
| **Input Tokens** | 420,212 | $1.26 |
| **Output Tokens** | 7,799 | $0.12 |
| **Total** | 428,011 | **$1.38** |

**Average per turn**: 15,008 input + 279 output = **$0.049/turn**

---

## Critical Issue: Menu Loop

### Action Breakdown
```
Esc  : 22 turns (79%)  ← STUCK IN MENU LOOP
@    :  4 turns (14%)  ← Opening character screen
i    :  2 turns (7%)   ← Opening inventory
g    :  1 turn  (4%)   ← Pickup attempt
```

### What Happened
1. **Turn 0-1**: AI opened inventory (`i`) to check resources - ✅ Good strategy
2. **Turn 2**: Opened character screen (`@`) to check vitals - ✅ Good
3. **Turns 3-27**: Got stuck pressing `Esc` repeatedly trying to exit menus - ❌ Problem
4. **Turn 28**: Finally at game screen, detected brute zombie, pressed Esc again

### Root Cause
The AI couldn't tell when it successfully exited menus. The screen parser is showing menu content in `visible_items`, so the AI thinks it's still in a menu even after escaping.

---

## Token Analysis

### Why 15K Input Tokens Per Turn?

**Expected**: ~4,500 tokens (game state + knowledge)
**Actual**: ~15,000 tokens (3.3x higher!)

**Likely causes**:
1. **Large knowledge base**: Each prompt includes full CDDA keybindings (thousands of keys)
2. **Menu content in state**: Inventory screens include massive item lists
3. **No caching**: Each API call sends full context (OpenRouter doesn't cache)

### Cost Projection
At current rate ($0.05/turn):
- **50 turns**: $2.45
- **100 turns**: $4.90
- **3-day survival (~200 turns)**: $9.80

**Note**: This is 10-14x more expensive than expected due to large prompts.

---

## Game State at End (Turn 28)

### Character Status
- **Health**: 100 (perfect)
- **Thirst**: Unknown (menu blocked visibility)
- **Hunger**: Unknown
- **Location**: evac shelter B-19
- **Inventory**: 5 protein rations, lighter, USB drive, emergency jacket

### Threats
- **brute zombie** detected nearby

### Items Visible
- 2-4 plastic bottles with clean water (frozen)
- 1 cardboard box with detergent
- 1 gallon jug of bleach
- 1 scrub brush

---

## Decision Quality Analysis

### Sample Decisions (showing reasoning)

**Turn 0**: `i` - "Need to check inventory to assess available resources"
- ✅ **Good strategic thinking**

**Turn 3**: `Esc` - "Currently stuck in the inventory pocket management screen. Need to escape"
- ✅ **Correct diagnosis**

**Turn 10**: `Esc` - "Exit the main menu to return to game and collect the clean water bottles"
- ⚠️ **Good intent, but AI can't tell menus are closed**

**Turn 22**: `Esc` - "Close the main menu to return to normal gameplay and assess character's vital stats"
- ❌ **Still thinks it's in menu after 19 Esc presses**

### AI Strengths Observed
1. ✅ Recognized need to check inventory first
2. ✅ Wanted to collect water (addressing thirst)
3. ✅ Detected brute zombie threat
4. ✅ Clear strategic reasoning in every decision

### AI Weaknesses Observed
1. ❌ Cannot detect when menus are successfully closed
2. ❌ Gets stuck in loops without escape strategy
3. ❌ No "give up and try different action" logic

---

## Cost Breakdown by Phase

### Menu Navigation Phase (Turns 0-2)
- **Turns**: 3
- **Tokens**: ~45K input + ~240 output
- **Cost**: ~$0.15

### Menu Loop Phase (Turns 3-27)
- **Turns**: 25
- **Tokens**: ~375K input + ~7,500 output
- **Cost**: ~$1.23 (87% of total cost!)

---

## Recommendations

### Immediate Fixes Needed

1. **Fix Screen Parser to Detect Menus**
   - Problem: Menu content appearing in `visible_items`
   - Solution: Add menu detection logic to set a `in_menu` flag
   - Impact: AI would know when Esc succeeded

2. **Reduce Prompt Size**
   - Problem: 15K tokens/turn is too expensive
   - Solutions:
     - Remove full keybindings list (send only relevant subset)
     - Compress knowledge base
     - Use shorter state descriptions
   - Target: Reduce to ~5K tokens/turn (3x cost reduction)

3. **Add Loop Detection**
   - Problem: AI repeated Esc 22 times without changing strategy
   - Solution: Track last N actions, force different action if looping
   - Impact: Prevent wasted turns and API costs

### Testing Strategy

**Before running full test batch**:
1. Fix screen parser menu detection
2. Test 5-turn run to verify menu navigation works
3. Optimize prompt size
4. Re-test and verify costs reduced to ~$0.015/turn
5. Then run full 10-attempt batch

---

## Comparison to Estimates

| Metric | Estimated | Actual | Variance |
|--------|-----------|--------|----------|
| Tokens/turn | 4,500 | 15,008 | **+233%** |
| Cost/turn | $0.014 | $0.049 | **+250%** |
| 50-turn cost | $0.70 | $2.45 | **+250%** |

---

## Next Steps

### Priority 1: Fix Menu Detection
```python
# In screen_parser.py, add:
def detect_menu_state(screen_text: str) -> bool:
    menu_indicators = [
        "Inventory Organization",
        "MAIN MENU",
        "Pocket 1:",
        "Currently modifying",
        "[RETURN] Context menu"
    ]
    return any(indicator in screen_text for indicator in menu_indicators)
```

### Priority 2: Reduce Token Usage
- Remove keybindings from prompt (send only common keys)
- Truncate visible_items to 10 most relevant
- Target: <5,000 tokens/turn

### Priority 3: Test Menu Fix
```bash
python tests/validation/test_harness_with_display.py --attempts 1 --max-turns 10
```

Verify AI can:
1. Open inventory
2. Successfully close it
3. Move to pick up items
4. Not get stuck in loops

---

## Positive Takeaways

Despite the menu loop issue, this test **validated**:

1. ✅ **OpenRouter Integration**: API calls working flawlessly
2. ✅ **Token Tracking**: Complete visibility into costs
3. ✅ **Decision Logging**: Full audit trail captured
4. ✅ **AI Reasoning Quality**: Strategic thinking evident in all decisions
5. ✅ **Infrastructure Stability**: Zero crashes, clean execution

**The foundation is solid** - we just need to fix menu detection and optimize costs.

---

## Cost Summary

**This 6-minute test cost**: **$1.38**

**If we ran full 10-attempt batch at this rate**:
- 10 attempts × 50 turns = 500 turns
- 500 turns × $0.049 = **$24.50 total**

**After optimization** (target $0.015/turn):
- 500 turns × $0.015 = **$7.50 total** ✅ Acceptable

---

## Conclusion

**Verdict**: Do NOT run full test batch yet. Fix menu detection first, then re-test.

**Timeline**:
1. Fix screen parser (1-2 hours)
2. Test menu navigation (15 minutes)
3. Optimize prompt size (30 minutes)
4. Validation run (15 minutes, ~$0.50)
5. Full batch run (10 attempts, ~$7.50)

**Total estimated cost to completion**: ~$8-10 (vs $25 if we don't optimize)

---

**Generated**: 2025-10-13
**Analyst**: Claude (Sonnet 4.5) via CDDAi analysis workflow
