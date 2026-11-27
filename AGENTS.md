# AGENTS.md

## Project Context
- **Overview:** A lightweight background daemon/utility that listens for a configurable global hotkey (default: `Pause`, e.g., configurable to `F9`) and toggles play/pause on the most recently active media session—including background browser tabs (YouTube, web players) and standalone desktop media players—without requiring window focus
- **Tech Stack:** Python3.12+
- **Target OS:** Windows 11 only. Linux and macOS are out of scope for now: do not add platform detection, abstraction layers, or cross-platform branches.

## Scope & Philosophy (Strict Minimalism)
- **Single-Purpose Utility:** This is strictly a minimalist, single-purpose background tool. Do **not** add unrequested features, abstractions, or "nice-to-haves" (no GUI, no system tray icon, no auto-updater, no startup registry installers, no CLI flag parsers, no complex plugin systems).
- **YAGNI (You Aren't Gonna Need It):** Write the simplest, most direct code that solves the exact requirement. Avoid over-engineering, premature abstractions, or excessive wrapper classes.

## Incremental Development Rules
- **Small Chunks Only:** Never write the entire application or large swaths of code in a single response. Implement **one small, isolated piece at a time** (e.g., 1 function, 1 module, or ~50–100 lines max per turn).
- **Plan -> Confirm -> Implement:** Before writing code for a new piece, briefly state the next single step you plan to build and wait for confirmation (or build just that single step and stop so I can review and test it).
- **Verify Each Step:** Ensure the current small piece runs and passes checks before moving on to the next component.

## Commands (Verify Before Finishing)
- **Install dependencies:** `python -m pip install -r requirements.txt`
- **Run app (foreground debug):** `python main.py`
- **Run tests:** `python -m pytest`
- **Lint & Typecheck:** Unknown at this time. I don't think I want this unless necessary

## Architecture & Implementation Rules
- **OS Media Session Integration (Do Not Simulate Media Keys Blindly):**
  - Interact with the Windows media session manager so the *most recently active* player receives the toggle cleanly without stealing window focus.
  - Use the Windows Runtime (`winrt-Windows.Media.Control`) `GlobalSystemMediaTransportControlsSessionManager` API (`get_current_session()` -> `try_toggle_play_pause_async()`).
  - *Fallback:* Only fall back to emitting a virtual `VK_MEDIA_PLAY_PAUSE` key event if explicitly configured or if no active session is available.
  - Fail fast with a clear error on startup if run on a non-Windows OS.
- **Global Hotkey Listener:**
  - Must capture key presses globally when the app is unfocused/minimized without blocking or swallowing unrelated keyboard input.
  - Debounce key-down events (or trigger on key-up) so holding the hotkey does not rapidly toggle play/pause multiple times.
- **Configuration File:**
  - Load settings from a user-editable file (`config.toml` or `config.json`) generated with sensible defaults on first run (`hotkey = "Pause"`).
  - Validate the configured key name on startup and log a clear error message if the key string is unrecognized.
- **Background Execution & Lifecycle:**
  - Run with minimal CPU/RAM overhead (event-driven listener, no tight polling loops).
  - Support clean shutdown on `SIGINT`/`SIGTERM`.

## Codebase Gotchas
- **Browser Media Sessions:** Chrome, Edge, and Firefox expose active/recent HTML5 `<video>` and `<audio>` tabs (like YouTube) to the OS media session manager automatically—do not attempt browser-specific extensions or DOM scraping.
- **Windows WinRT Async:** Calling `winrt` async methods from a synchronous hotkey callback requires running them on a dedicated `asyncio` event loop thread.

## Boundaries & Stop Rules
- **Ask before:** Adding system tray GUI dependencies, auto-start/registry installers, or heavy third-party frameworks.
- **Never:** Hardcode file paths (use `%APPDATA%` for config, or relative paths cleanly), log sensitive keystrokes outside the configured hotkey, or leave zombie background processes during tests.
- **Workflow:** Keep the codebase modular (`config`, `hotkey`, `media`, `main`).

## Global Coding Standards
- **DRY**: Extract patterns after second duplication. Not before.
- **Fail Fast**: Explicity errors beat silent failures.
- **Simple First**: Write the obvious solution, optimize only if needed.
- **Semantic Naming**: Name variables, parameters, etc in such a way that they are self documenting.

## Special Coding Standards
- **Function Argument spacing**: The only spaces in a function declaration should be after a comma (e.g., `def foo(value: int, opts: dict[str, bool] | None = None) -> None:` should be `def foo(value:int, opts:dict[str bool]|None=None) -> None:`)
- **Long Function Declarations**: Use flag style function declarations if there are a lot of arguments. Arguments start on the first line of declaration and every additional line is proceeded with two additional tabs. The ending parenthesis and colon should never be on its own line. When calling a function the arugments should **always** start on the same line and any additional lines needed should be spaced so they line up with the first argument.
