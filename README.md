# CDDAi

CDDAi provides automated control and monitoring for Cataclysm: Dark Days Ahead (CDDA). Story 1.1 establishes the foundational project layout and prepares the execution layer for a forthcoming `TerminalController`.

## Project Structure

```
src/
  cddai/
    execution/
tests/
  unit/
docs/
```

Directories under `src/` and `tests/` include `__init__.py` files so the packages can be imported in future stories.

## Environment Setup

1. Ensure Python 3.11 or newer is installed (`python3 --version`).
2. Create a virtual environment in the repository root:
   ```bash
   python3 -m venv .venv
   ```
3. Activate the virtual environment:
   ```bash
   source .venv/bin/activate
   ```
4. Upgrade `pip` and install dependencies:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

The `requirements.txt` file pins `pexpect==4.9.0` for process control and `pytest==7.4.3` for tests that will be introduced in later stories.

## Running Tests

After activating the virtual environment, run the test suite with:

```bash
pytest
```

Future stories will add the implementation and tests referenced in this guide.

### Measuring Coverage

The project includes a lightweight coverage helper powered by Python's built-in `trace` module. Run it from the repository root to verify Acceptance Criterion 9:

```bash
python tools/run_coverage.py
```

The script executes `pytest`, reports per-file coverage for `src/cddai/`, and enforces an 80% minimum threshold. Adjust `--pytest-args` to forward additional options to `pytest` if needed.

## Configuring the CDDA Executable Path

The `TerminalController` expects an absolute path to the CDDA executable. On macOS installations this typically lives under the application bundle, for example:

```bash
/Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles
```

You can store the path in an environment variable for convenience:

```bash
export CDDA_EXECUTABLE="/Applications/Cataclysm.app/Contents/MacOS/cataclysm-tiles"
```

Provide this value when instantiating `TerminalController`:

```python
import os
from pathlib import Path
from cddai.execution.terminal_controller import TerminalController
from cddai.perception import ScreenCapture

controller = TerminalController(Path(os.environ["CDDA_EXECUTABLE"]))
capture = ScreenCapture(controller)
```

The controller validates that the file exists and is executable before attempting to spawn the process.

## Screen Capture Usage

The perception layer introduces a `ScreenCapture` component that waits for terminal output to stabilize before returning the buffer. Inject an active `TerminalController` and call `capture_screen()` whenever you need the latest ASCII snapshot:

```python
raw_buffer = capture.capture_screen()
```

The method logs at `DEBUG` when a stable screen is captured and warns at `WARNING` if the output flaps beyond the 500 ms timeout. When no new output is available, it returns the last successfully captured frame to keep downstream parsing resilient.

### ANSI Escape Handling

Use `ScreenCapture.strip_ansi_codes()` to remove color/style escape sequences prior to parsing:

```python
clean_buffer = capture.strip_ansi_codes(raw_buffer)
```

The helper relies on the regex pattern `\033\[[0-9;]*m`, covering common CDDA color encodings and safely returning plain text when no escape codes are present.

## JSON Reader Usage

`JSONReader` provides structured access to CDDA save files, item definitions, and crafting recipes. Instantiate it with the root of the CDDA data directory—the same location that contains the `save/` folder and `data/json/` tree:

```python
from pathlib import Path
from cddai.perception import JSONReader

reader = JSONReader(Path("/Applications/Cataclysm.app/Contents/Resources/data"))

player_state = reader.read_save_file("default")
if player_state:
    print(player_state["health"]["torso"])

water = reader.get_item_definition("water_clean")
stone_recipe = reader.get_recipe("stone_knife")
```

Core behaviors:

- Automatically scans `save/` and its world subdirectories for `{character}.sav`, selecting the most recently updated file when duplicates exist.
- Save files are treated as dynamic data and re-read on every call. Missing saves return `{}` with a warning, while JSON decoding issues raise `ValueError` that includes the filename for rapid debugging.
- Item and recipe lookups are cached after the first hit to avoid repeatedly traversing the `data/json` tree. Subsequent calls are returned immediately from memory.
- The reader tolerates both list-based and single-object JSON layouts (a common CDDA quirk) and skips any corrupted definition files with a warning, continuing the search.
- Recipes are matched on their `result` field per CDDA conventions rather than `id`.
- Missing save fields fall back to safe defaults (e.g., vitals reset to healthy values, counters default to zero) so downstream consumers always receive a complete payload.

## Additional Notes

- `.gitignore` excludes virtual environment directories, Python cache files, IDE metadata, and common build artifacts.
- Documentation for story context lives under `docs/`. Story execution updates the relevant markdown files in that directory.
