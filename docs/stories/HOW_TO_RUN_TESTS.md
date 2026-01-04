# How to Run 3-Day Survival Test Batch (Story 2.6)

## Prerequisites

- ✅ CDDA installed and configured (`cdda/Cataclysm.app`)
- ✅ CDDAi installed with all dependencies (`pip install -e .`)
- ✅ Test harness ready (`tests/validation/test_harness_3day_survival.py`)
- ⚠️  Claude API access configured
- ⚠️  Significant time commitment (5-10 hours for full batch)
- ⚠️  Significant API costs (hundreds of decisions per run)

## Quick Start

### Dry Run (Testing Infrastructure Only)
```bash
python tests/validation/test_harness_3day_survival.py \
  --attempts 2 \
  --batch-name "infrastructure-test" \
  --dry-run
```

### Real Test Batch (Story 2.6 Task 2)
```bash
# Run the full 10-attempt baseline batch
python tests/validation/test_harness_3day_survival.py \
  --attempts 10 \
  --batch-name "baseline" \
  --log-level INFO
```

### Smaller Test Batch (For Quick Validation)
```bash
# Run 3 attempts to validate integration
python tests/validation/test_harness_3day_survival.py \
  --attempts 3 \
  --batch-name "validation-batch" \
  --log-level DEBUG
```

## Command-Line Options

- `--attempts N`: Number of test attempts to run (default: 10)
- `--batch-name NAME`: Name for this test batch (appears in reports)
- `--output-dir PATH`: Directory for logs and reports (default: `./logs`)
- `--log-level LEVEL`: Logging verbosity (DEBUG, INFO, WARNING, ERROR)
- `--dry-run`: Simulation mode (no real CDDA, no API calls)

## Output

### Decision Logs
Each test attempt generates a JSONL file in `logs/`:
```
logs/session_20251012_235120_attempt01.jsonl
logs/session_20251012_235120_attempt02.jsonl
...
```

### Summary Report
After batch completion, a summary report is generated:
```
logs/test_summary_20251012_235122.md
```

Contains:
- Success rate (target: ≥80%)
- Performance metrics (avg latency, target: <5s)
- Failure mode breakdown
- Recommendations for refinement

## What Happens During a Test Run

1. **Initialization** (~10s)
   - Validates CDDA configuration
   - Initializes full component stack (Terminal, Perception, Knowledge, Decision, Logging)

2. **CDDA Session** (~30-60 min per attempt)
   - Starts CDDA game
   - Runs autonomous DecisionEngine with goal "survive 3 days"
   - Makes decisions every turn (1-2 minutes game-time per decision)
   - Logs all decisions, state, reasoning, latency

3. **Analysis** (~5s)
   - Parses decision log
   - Determines success/failure
   - Extracts metrics (latency, decision count, survival time)

4. **Reporting** (~1s)
   - Displays attempt summary
   - Updates batch statistics

5. **Completion**
   - Generates final summary report
   - Calculates aggregate metrics
   - Provides recommendations

## Time and Cost Estimates

### Single Attempt
- **Duration**: 30-60 minutes
- **Decisions**: 200-400+ (target: 4320 minutes / ~1.5 min per decision = ~288 decisions)
- **API Calls**: 200-400+ calls to Claude
- **Cost**: ~$2-5 per attempt (estimate, depends on token usage)

### Full Batch (10 Attempts)
- **Duration**: 5-10 hours
- **Total Decisions**: 2000-4000+
- **Total API Calls**: 2000-4000+
- **Total Cost**: ~$20-50

### Recommendation
Start with 3-5 attempts to validate integration and estimate costs before running full 10-attempt batch.

## Monitoring Progress

The test harness displays real-time progress:
```
[ATTEMPT 1/10] Starting test run...

  Turn 001: move_north (Avoiding threat ahead)
    Health: 100 | Thirst: 0 | Hunger: 0
    Latency: 1523 ms

  Turn 002: pickup_item (Water bottle found)
    Health: 100 | Thirst: 5 | Hunger: 10
    Latency: 1678 ms

...

  ✓ SUCCESS
  Survival time: 4320.0 minutes (3 days)
  Decisions made: 287
  Avg latency: 1842.3 ms
```

## Troubleshooting

### CDDA Not Found
```
FileNotFoundError: CDDA executable not found
```
**Solution**: Ensure `cdda/Cataclysm.app` exists or set `CDDA_PATH` environment variable

### API Errors
```
Exception: Claude API error
```
**Solution**: Verify Claude API is accessible, check API key configuration

### Game Crashes
```
failure_mode: "exception"
```
**Solution**: Check decision log for details, may need to restart batch

### Long Latency
```
Average latency: 8523 ms (exceeds 5s target)
```
**Solution**: May indicate API throttling or complex game states requiring prompt optimization

## Next Steps After Test Batch

1. **Review Summary Report** - Analyze success rate and failure modes
2. **Task 3: Failure Analysis** - Categorize failures, identify root causes
3. **Task 4-5: Refinement** - Update knowledge base or prompts based on findings
4. **Task 6: Iteration** - Run additional batches until ≥80% success rate achieved

## Important Notes

- ⚠️  Test runs cannot be paused/resumed (each attempt is atomic)
- ⚠️  Game state is reset between attempts (fresh "shelter start" each time)
- ⚠️  Logs are preserved for all attempts (successful and failed)
- ⚠️  Dry-run mode recommended for validating changes before real runs
