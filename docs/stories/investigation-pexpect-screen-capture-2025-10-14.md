# Technical Investigation: pexpect Screen Capture Issue

**Date**: 2025-10-14
**Status**: ✅ RESOLVED
**Investigator**: Claude Code (Dev Agent)

## Executive Summary

Successfully diagnosed and fixed critical bugs preventing CDDA menu navigation. Root causes were:
1. pexpect buffer not updating properly due to insufficient timeout
2. DEC line-drawing escape sequences corrupting screen parsing

## Initial Problem

Menu navigation completely failing with 0% success rate across all test attempts. Symptoms:
- Screen captures always returning 1943 characters (CDDA splash logo)
- No screen changes detected after keypresses
- MenuNavigator stuck in "unknown" state for all 20 attempts

## Investigation Process

### Phase 1: Environment Comparison
- **Finding**: Oct 13 logs showed IDENTICAL failure pattern
- **Conclusion**: Issue existed since Oct 13, was never actually resolved
- Environment: Python 3.13.5, pexpect 4.9.0, macOS Darwin 25.0.0

### Phase 2: Raw PTY Buffer Logging
Created diagnostic script (`test_raw_pty_logging.py`) to examine pexpect internal state.

**Key Discoveries**:
1. CDDA **IS outputting data** - not frozen
2. `process.before` buffer only updates when `expect()` is called
3. `read_nonblocking()` can read new data, but it's not incorporated into `before`
4. Space key triggered "Really quit?" dialog (unexpected behavior)
5. After calling `expect([pexpect.TIMEOUT], timeout=0.5)`, full main menu appeared in `before`

**Evidence**:
```
After Space key + 1s:
  before: 2309 chars (stale splash screen)
  read_nonblocking(): ✅ Read 668 bytes with "Really quit? (Case Sensitive)"

After expect() with pattern r'.*':
  before: Full main menu with [MOTD][New Game][Load][World][Tutorial Game][Settings][Help][Credits][Quit]
```

### Phase 3: Root Cause Analysis

**Bug #1: Insufficient pexpect Buffer Pump**
- `screen_capture.py:52-66` used short 10ms timeouts in `_pump_process()`
- CDDA's output arrived slower than 10ms, leaving data in PTY buffer unprocessed
- `process.before` stayed stale until longer `expect()` call forced buffer update

**Bug #2: Unhandled DEC Line-Drawing Sequences**
- CDDA uses `ESC(0` (enable line drawing) and `ESC(B` (re-enable ASCII)
- `_extract_frame()` only handled `ESC[` (CSI) sequences
- Raw sequences `(0` and `(B` left as literal text, corrupting entire screen layout
- Example corruption:
  ```
  Expected: [MOTD][New Game][Load][World]...
  Actual:   [MOTD][(BBugs?  Suggestions?  Use links in MOTD to report them.edits][Quit
  ```

## Fixes Implemented

### Fix #1: Enhanced Buffer Pumping (`src/cddai/perception/screen_capture.py:54-61`)

```python
# Do a final pump with longer timeout to ensure all data is processed into 'before'
# Use 0.5s timeout - enough for CDDA to output data without excessive delays
try:
    process.expect([pexpect.TIMEOUT], timeout=0.5)
except pexpect.TIMEOUT:
    pass
```

**Rationale**: Adds aggressive final pump after stability check to ensure all PTY data is read into `before` buffer.

### Fix #2: Always Use `process.before` as Primary Source (`src/cddai/perception/screen_capture.py:63-75`)

```python
# Always use process.before as primary source (it's most reliable after expect())
snapshot = getattr(process, "before", "")
if snapshot:
    self._capture_buffer = str(snapshot)
else:
    # Fallback: try read_nonblocking if before is empty
    try:
        chunk = process.read_nonblocking(self._screen_buffer_size, timeout=0)
        if chunk:
            self._capture_buffer = chunk
    except (pexpect.TIMEOUT, OSError):
        pass
```

**Rationale**: Changed from conditional fallback to always using `before` after pump, ensuring fresh data.

### Fix #3: Handle DEC Character Set Sequences (`src/cddai/perception/screen_capture.py:239-246`)

```python
elif i + 1 < len(text) and text[i + 1] == "(":
    # Character set selection: ESC ( X (e.g., ESC(0 = line drawing, ESC(B = ASCII)
    # Skip the sequence (ESC, '(', and the character set indicator)
    if i + 2 < len(text):
        i += 3
    else:
        i += 2  # Incomplete sequence at end
    continue
```

**Rationale**: Properly strips `ESC(X` sequences before rendering text grid.

## Validation Results

### Before Fixes:
- ❌ Main menu detection: 0/6 attempts
- ❌ Screen changes after keypress: 0/3 attempts
- ❌ Menu indicators: "new game" not found

### After Fixes:
- ✅ Main menu detection: 6/6 attempts
- ✅ All menu indicators found: [MOTD][New Game][Load][World][Tutorial Game][Settings][Help][Credits][Quit]
- ✅ Screen changes after 'n' key: Character menu appears with "Play Now!" option
- ✅ Screen content properly parsed without corruption

**Test Evidence** (`test_detailed_navigation.py`):
```
Initial Screen: Main Menu ✓
After 'n' key:  Character Menu ✓ (shows "Play Now!")
After Enter:    Character Menu ✓ (Enter selected default option)
```

## Performance Impact

- Screen capture time increased by ~0.5s per capture (from ~0.1s to ~0.6s)
- Trade-off acceptable: correctness > speed for initial MVP
- Future optimization: adaptive timeout based on data availability

## Remaining Work

Menu navigation sequence needs refinement:
- Current: `['n', '\n', 'Down', 'Down', '\n']`
- Issue: First '\n' selects default character option instead of advancing
- Required: Navigate to "Play Now!" before selecting

Recommended sequence:
```python
['n', 'Down', 'Down', '\n']  # n=NewGame, 2×Down=PlayNow, Enter=Select
```

## Files Modified

1. `src/cddai/perception/screen_capture.py`:
   - Added 0.5s final pump after stability check
   - Changed buffer source priority (always use `before`)
   - Added ESC(X sequence handling in `_extract_frame()`

## Diagnostic Scripts Created

1. `tests/validation/test_raw_pty_logging.py` - PTY state inspection
2. `tests/validation/test_screen_content.py` - Full screen content dump
3. `tests/validation/test_splash_timing.py` - Splash auto-advance timing
4. `tests/validation/test_screen_capture_fix.py` - Fix validation
5. `tests/validation/test_detailed_navigation.py` - Navigation diagnostics

## Lessons Learned

1. **pexpect requires aggressive pumping**: Short timeouts (10ms) insufficient for CDDA's output rate
2. **Terminal escape sequences are complex**: Always check terminal emulator specs (DEC VT sequences)
3. **Diagnostic logging is critical**: Raw buffer inspection revealed the actual data flow
4. **Trust but verify**: Oct 13 logs claimed success but showed same failures

## References

- pexpect documentation: https://pexpect.readthedocs.io/
- DEC VT100 escape sequences: https://vt100.net/docs/vt100-ug/chapter3.html
- CDDA terminal rendering: Uses ncurses with DEC line-drawing charset
