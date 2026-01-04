# OpenRouter API Setup Guide

**Last Updated**: 2025-10-13
**Purpose**: Run autonomous CDDAi tests with Claude Sonnet 4.5 via OpenRouter API

---

## Quick Start (3 Steps)

### 1. Install the Anthropic SDK

```bash
cd "/Users/rek/MAIN/1. Projects/CDDAi"
pip install -r requirements.txt
```

This installs `anthropic==0.39.0` which is needed for API calls.

### 2. Set Your OpenRouter API Key

```bash
export OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

**Note**: This key is stored in your terminal session. You'll need to re-export it if you open a new terminal.

### 3. Run the Test

**Option A - Using the helper script (recommended):**
```bash
./run_test_with_openrouter.sh
```

**Option B - Direct command:**
```bash
python tests/validation/test_harness_3day_survival.py --attempts 1 --batch-name "openrouter-test"
```

---

## What You'll See

### Test Initialization
```
========================================
CDDAi OpenRouter API Test
========================================

✓ OpenRouter API key detected

Installing dependencies...
✓ Dependencies installed

OpenRouter Pricing Info:
  Model: anthropic/claude-sonnet-4.5
  Input:  ~$3.00 per million tokens
  Output: ~$15.00 per million tokens

  Estimated cost per 50-turn run: $0.10 - $0.30
```

### During Gameplay
```
[ATTEMPT 1/1] Starting test run...

INFO: Using OpenRouter API mode (model: anthropic/claude-sonnet-4.5)
INFO: Spawning CDDA process...
INFO: MenuNavigator reached gameplay in 42.3s
INFO: Starting decision loop (goal: Survive 3 days in-game time)

[Turn 1] Decision: ';' - Look around to survey the shelter
INFO: API usage - Input tokens: 4521, Output tokens: 45
INFO: Decision latency: 1847ms

[Turn 2] Decision: 'k' - Move north to explore shelter
INFO: API usage - Input tokens: 4689, Output tokens: 42
INFO: Decision latency: 1923ms

[Turn 3] Decision: 'e' - Examine nearby items
INFO: API usage - Input tokens: 4702, Output tokens: 38
INFO: Decision latency: 1801ms
```

### Token Usage Tracking

The system automatically logs token usage for each API call:

```
INFO: API usage - Input tokens: 4521, Output tokens: 45
```

**Understanding the numbers:**
- **Input tokens** = Size of prompt (game state + knowledge + instructions)
- **Output tokens** = Size of Claude's response (JSON decision + reasoning)

**Example cost calculation:**
- Input: 4,521 tokens × $3.00/1M = $0.0136
- Output: 45 tokens × $15.00/1M = $0.00068
- **Total for this turn**: ~$0.014

For a 50-turn run:
- 50 turns × $0.014 = **~$0.70 total**

---

## Monitoring Credit Usage

### Real-time Monitoring (in logs)

Watch the decision log file while the test runs:

```bash
# In a second terminal:
tail -f logs/session_*.jsonl | grep "API usage"
```

You'll see live token counts for each decision.

### Post-Test Analysis

After the test completes, analyze total token usage:

```bash
# Count total API calls
grep "API usage" logs/session_*.jsonl | wc -l

# Sum input tokens
grep "API usage" logs/session_*.jsonl | \
  grep -oE "Input tokens: [0-9]+" | \
  awk '{sum+=$3} END {print "Total input tokens:", sum}'

# Sum output tokens
grep "API usage" logs/session_*.jsonl | \
  grep -oE "Output tokens: [0-9]+" | \
  awk '{sum+=$3} END {print "Total output tokens:", sum}'
```

### OpenRouter Dashboard

Visit **https://openrouter.ai/activity** to see:
- Real-time credit balance
- Request history with timestamps
- Per-request costs
- Total spending

---

## Cost Estimates

### Single Test Run (50 turns)

| Component | Tokens | Rate | Cost |
|-----------|--------|------|------|
| **Input** (avg 4,500 per turn) | 225,000 | $3.00/1M | **$0.68** |
| **Output** (avg 40 per turn) | 2,000 | $15.00/1M | **$0.03** |
| **Total** | 227,000 | — | **$0.71** |

### Full Test Batch (10 attempts × 50 turns)

| Scenario | Turns | Estimated Cost |
|----------|-------|----------------|
| 10 attempts (500 turns) | 500 | **$7.10** |
| 10 attempts with early failures (avg 30 turns) | 300 | **$4.26** |

### Budget-Friendly Testing

**Start small:**
```bash
# Run a 10-turn test first (~$0.14)
python tests/validation/test_harness_with_display.py --attempts 1 --max-turns 10
```

**Monitor cost per turn** before committing to long runs.

---

## Troubleshooting

### Error: "anthropic package not installed"

```bash
pip install anthropic==0.39.0
```

### Error: "API key required for API mode"

Make sure the environment variable is set:
```bash
echo $OPENROUTER_API_KEY
```

Should print your API key (starts with `sk-or-v1-...`)

If empty, set it again:
```bash
export OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### Error: "Invalid API key"

Your OpenRouter key might have expired or been revoked. Check:
1. Visit https://openrouter.ai/keys
2. Verify your key is active
3. Generate a new key if needed

### High Latency (>5s per turn)

This could indicate:
- OpenRouter API slowness (check https://status.openrouter.ai)
- Large knowledge base in prompts (expected - our prompts are ~4,500 tokens)
- Network issues

Normal latency for Claude Sonnet 4.5: **1.5-3s per turn**

---

## Switching Between API Providers

### Use OpenRouter (current setup)
```bash
export OPENROUTER_API_KEY=sk-or-v1-...
unset ANTHROPIC_API_KEY
```

### Use Anthropic Direct API
```bash
export ANTHROPIC_API_KEY=sk-ant-...
unset OPENROUTER_API_KEY
```

### Use File-Based Mode (no API costs)
```bash
unset OPENROUTER_API_KEY
unset ANTHROPIC_API_KEY
```

The test harness automatically detects which mode to use based on which key is set.

---

## Next Steps After Testing

1. **Review Decision Quality**: Check `logs/session_*.jsonl` for reasoning
2. **Analyze Failures**: Look for patterns in failure modes
3. **Iterate Knowledge Base**: Refine based on poor decisions
4. **Run Full Batch**: Once confident, run 10-attempt batch for AC completion

---

## Support & Documentation

- **OpenRouter Docs**: https://openrouter.ai/docs
- **Anthropic API Docs**: https://docs.anthropic.com/
- **CDDAi Story 2.6**: `docs/stories/story-2.6.md`
- **Decision Logging**: `docs/tech-spec-epic-2.md` (Section 4.5)

---

**Ready to test?** Run `./run_test_with_openrouter.sh` to begin! 🚀
