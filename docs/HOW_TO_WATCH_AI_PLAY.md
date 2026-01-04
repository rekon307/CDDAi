# How to Watch the AI Play CDDA in Real-Time

You have several options to watch the AI control CDDA gameplay beyond just reading logs.

---

## Option 1: Live Display Mode (Easiest - Recommended)

Use the special display-enabled test harness:

```bash
cd "/Users/rek/MAIN/1. Projects/CDDAi"

# Watch with API mode (fully autonomous):
ANTHROPIC_API_KEY=sk-ant-your-key-here \
  python tests/validation/test_harness_with_display.py --attempts 1 --batch-name "watch-run"

# Watch with file-based mode (you provide decisions):
python tests/validation/test_harness_with_display.py --attempts 1 --batch-name "watch-manual"
```

**What you'll see:**
- CDDA game output rendered directly in your terminal
- Menu navigation in real-time
- Character exploring the shelter
- Status updates, threat encounters, and decisions being executed
- Turn-by-turn gameplay with AI reasoning displayed between turns

**Pros:**
- ✅ Simple - just run one command
- ✅ See exactly what the AI sees
- ✅ Full terminal output with colors and formatting

**Cons:**
- ⚠️ Output is fast - game updates quickly
- ⚠️ Decision reasoning appears between gameplay frames

---

## Option 2: tmux Split Screen (Advanced)

Watch the game in one pane and logs/decisions in another:

```bash
# Terminal 1: Start test harness with display
tmux new-session -s cdda-watch
python tests/validation/test_harness_with_display.py --attempts 1

# Terminal 2 (split horizontally): Watch decision logs live
tmux split-window -h
tail -f logs/session_*.jsonl | jq -r '.reasoning'

# Navigate tmux:
# Ctrl+B then arrow keys to switch panes
# Ctrl+B then d to detach (game continues in background)
```

**What you'll see:**
- Left pane: Live CDDA gameplay
- Right pane: Streaming decision reasoning

**Pros:**
- ✅ Organized view - game + decisions side-by-side
- ✅ Can scroll back through decision history
- ✅ Professional monitoring setup

---

## Option 3: Record Terminal Session (For Demos)

Record the entire session for later playback:

```bash
# Install asciinema (if not already installed):
brew install asciinema

# Record a session:
asciinema rec cdda-ai-demo.cast -c \
  "python tests/validation/test_harness_with_display.py --attempts 1 --batch-name demo"

# Play it back later:
asciinema play cdda-ai-demo.cast

# Share it online:
asciinema upload cdda-ai-demo.cast
```

**Pros:**
- ✅ Perfect for demos and portfolios
- ✅ Can pause, rewind, and fast-forward
- ✅ Shareable links

---

## Option 4: Dual Terminal - Game + Commentary

Run game and decision commentary in separate terminals:

**Terminal 1 - Game Display:**
```bash
python tests/validation/test_harness_with_display.py --attempts 1
```

**Terminal 2 - Live Decision Commentary:**
```bash
# Watch decisions as they're made:
watch -n 0.5 "tail -5 logs/session_*.jsonl | jq -r '.reasoning'"

# Or stream the decision file:
tail -f /tmp/cdda_prompt.txt
```

**Pros:**
- ✅ Separate game view from decision analysis
- ✅ Can focus on either stream independently

---

## Option 5: Debug Mode with Frame Capture

See individual frames and make decisions interactively:

```bash
python tests/validation/run_with_claude_code.py --max-turns 100 --goal "survive 3 days"

# In another terminal, monitor:
watch -n 1 "cat /tmp/cdda_prompt.txt | head -30"
```

This shows:
- Current game state
- Available actions
- Knowledge provided to AI
- Perfect for debugging specific situations

---

## Comparison Table

| Method | Setup Complexity | Real-Time View | Decision Visibility | Best For |
|--------|------------------|----------------|---------------------|----------|
| **Live Display** | ⭐ Easy | ✅ Yes | Interleaved | Quick demos |
| **tmux Split** | ⭐⭐ Medium | ✅ Yes | Side-by-side | Development |
| **Record (asciinema)** | ⭐⭐ Medium | ✅ Yes | Included | Portfolios |
| **Dual Terminal** | ⭐ Easy | ✅ Yes | Separate window | Analysis |
| **Debug Mode** | ⭐ Easy | Frame-by-frame | Full prompts | Debugging |

---

## What You'll Actually See

When watching the AI play, you'll observe:

**During Menu Navigation (first 40 seconds):**
```
[Game menu with ASCII art]
→ AI presses 'N' (New Game)
→ AI presses '!' (Random character)
→ AI presses 'S' (Start)
[Loading screen with progress...]
```

**During Gameplay:**
```
╔═══════════════════════════════════╗
║ Health: ################          ║
║ Thirst: ########........          ║
║ Hunger: ..........+               ║
║                                   ║
║     @    [you in shelter]         ║
║    #.#   [walls and floor]        ║
║                                   ║
╚═══════════════════════════════════╝

[Turn 5] AI Decision: 'k' (Move north)
Reasoning: "Explore northern section of shelter for supplies"
```

**When Threats Appear:**
```
║     @    [your character]         ║
║    #.#                            ║
║      Z   [BRUTE ZOMBIE!]          ║

[Turn 45] AI Decision: 'k' (Move away from threat)
Reasoning: "Retreat from brute zombie - no weapon equipped"
[Knowledge switched to: combat_tactics]
```

---

## Tips for Optimal Viewing

1. **Terminal Size**: Use at least 170 columns × 80 rows
   ```bash
   # Set terminal size:
   printf '\033[8;80;170t'
   ```

2. **Font**: Use a monospace font for proper CDDA display
   - Recommended: Menlo, Monaco, or Courier New

3. **Scrollback**: Enable unlimited scrollback in your terminal preferences to review past frames

4. **Screenshots**: Use Cmd+Shift+4 (macOS) to capture interesting moments

5. **Slow Motion**: Add sleep delays between decisions for easier viewing:
   ```python
   # In test harness, after each decision:
   time.sleep(2)  # Pause 2 seconds between turns
   ```

---

## Example Command for Your First Watch

```bash
cd "/Users/rek/MAIN/1. Projects/CDDAi"

# Make sure you have API key set:
export ANTHROPIC_API_KEY=sk-ant-your-key-here

# Run a short 20-turn demonstration:
python tests/validation/test_harness_with_display.py \
  --attempts 1 \
  --batch-name "first-watch"

# Or if you want to control it manually:
python tests/validation/run_with_claude_code.py --max-turns 20 --goal "explore shelter"
```

Then sit back and watch the AI navigate, explore, and survive!

---

## Troubleshooting

**Problem**: Display is garbled or colorless
- **Solution**: Ensure `TERM=xterm-256color` is set (already handled in code)

**Problem**: Game is too fast to read
- **Solution**: Use file-based mode where you control pacing, or add sleep delays

**Problem**: Can't see decision reasoning
- **Solution**: Use tmux split screen or dual terminal setup

**Problem**: Want to pause and inspect
- **Solution**: Use file-based mode - game waits for your decision file

---

Enjoy watching your AI play! 🎮🤖
