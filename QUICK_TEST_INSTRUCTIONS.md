# Quick Test Instructions - OpenRouter API

**API Key**: Hardcoded internally for testing (see TODO in test_harness_3day_survival.py line 192)
**Status**: ✅ API connection verified working (uses OpenRouter's OpenAI-compatible endpoint)
**Latest Fix**: ✅ Screen buffer accumulation bug fixed (Oct 13 2025) - costs reduced 3x!

---

## Run a Single Test (Recommended First)

```bash
cd "/Users/rek/MAIN/1. Projects/CDDAi"
./run_test_with_openrouter.sh
```

This will:
1. Install dependencies (`pip install anthropic`)
2. Run 1 test attempt (~50 turns or until 3-day survival)
3. Log all decisions to `logs/session_*.jsonl`
4. Show token usage for cost tracking

**Expected cost**: ~$0.70 per 50-turn run

---

## Monitor Token Usage (Live)

In a second terminal while test runs:

```bash
tail -f logs/session_*.jsonl | grep "API usage"
```

You'll see:
```
INFO: API usage - Input tokens: 4521, Output tokens: 45
```

---

## Watch the AI Play (Live Display)

To see CDDA gameplay in real-time while testing:

```bash
python tests/validation/test_harness_with_display.py --attempts 1 --batch-name "watch-api"
```

---

## Check Results

After test completes:

```bash
# View latest decision log
ls -lt logs/session_*.jsonl | head -1

# Count total decisions made
grep '"turn":' logs/session_*.jsonl | wc -l

# View decision reasoning
jq -r 'select(.event_type == "decision_made") | "Turn \(.turn): \(.action) - \(.reasoning)"' logs/session_*.jsonl | tail -20
```

---

## Cost Tracking

**Check OpenRouter balance**: https://openrouter.ai/activity

**Calculate total tokens from log**:
```bash
# Sum input tokens
grep "Input tokens:" logs/session_*.jsonl | grep -oE "[0-9]+" | awk '{sum+=$1} END {print "Total input:", sum}'

# Sum output tokens
grep "Output tokens:" logs/session_*.jsonl | grep -oE "[0-9]+" | awk '{sum+=$1} END {print "Total output:", sum}'
```

**Pricing** (Claude Sonnet 4.5):
- Input: $3.00 per 1M tokens
- Output: $15.00 per 1M tokens

---

## Run Full Test Batch (Story 2.6 AC#1)

Once you've validated a single run works:

```bash
python tests/validation/test_harness_3day_survival.py --attempts 10 --batch-name "story-2.6-batch1"
```

**Expected cost**: ~$7.00 for 10 attempts

---

## Troubleshooting

**Error: "anthropic package not installed"**
```bash
pip install anthropic==0.39.0
```

**Error: "Failed to spawn CDDA"**
- Check CDDA path is correct: `python -c "from cddai.config import get_cdda_executable_path; print(get_cdda_executable_path())"`

**High latency (>5s per turn)**
- Normal latency: 1.5-3s per turn
- Check OpenRouter status: https://status.openrouter.ai

---

## Files Modified for API Support

- `src/cddai/decision/ai_interface.py` - Added `_call_claude_api()` method
- `tests/validation/test_harness_3day_survival.py` - Hardcoded API key (line 192)
- `requirements.txt` - Added `anthropic==0.39.0`

**TODO before public release**: Remove hardcoded API key from test_harness_3day_survival.py

---

**Ready?** Just run: `./run_test_with_openrouter.sh`
