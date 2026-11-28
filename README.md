# media_btn

A small background utility for Windows 11. Press a global hotkey (default: `Pause`) to toggle play/pause on the most recently active media session, including browser tabs such as YouTube, without switching windows.

## Setup

```
python -m pip install -r requirements.txt
```

Requires Python 3.12 or newer.

## Running

Foreground, with console output (good for testing):

```
python main.py
```

Press `Ctrl+C` to quit.

## Configuration

On first run a config file is created at `%APPDATA%\media_btn\config.toml`:

```toml
hotkey = "Pause"
```

Change `hotkey` to any key name `pynput` knows, such as `F9`. Names are case-insensitive. If the name is not recognized, the app logs the list of valid names and exits. Restart the app after editing the file.

## Logs

Log output goes to `%APPDATA%\media_btn\media_btn.log` (rotated at about 512 KB, with one backup). When running without a console, this file is the only place errors appear, so check it first if something is not working.

To open the folder: press `Win+R`, type `%APPDATA%\media_btn`, and press Enter.

## Run at login with no window

`pythonw.exe` is the same interpreter as `python.exe` but never opens a console window, so there is nothing to close by accident. A shortcut in your Startup folder launches it at every login.

### 1. Find your `pythonw.exe` and project path

In a terminal, run:

```
python -c "import sys, pathlib; print(pathlib.Path(sys.executable).with_name('pythonw.exe'))"
```

Copy the path it prints. You also need the full path to this project folder (the one containing `main.py`).

### 2. Create the shortcut

1. Press `Win+R`, type `shell:startup`, and press Enter. The Startup folder opens.
2. Right-click inside it and choose **New**, then **Shortcut**.
3. For the location, enter the `pythonw.exe` path in quotes, a space, then the `main.py` path in quotes. Example:

   ```
   "C:\Users\YOU\AppData\Local\Python\pythoncore-3.12-64\pythonw.exe" "C:\projects\media_btn\main.py"
   ```

4. Name it `media_btn` and click **Finish**.
5. Right-click the new shortcut, choose **Properties**, and set **Start in** to the project folder, for example `C:\projects\media_btn`. This step is required, because `main.py` imports its sibling modules by name and needs to run from that folder.
6. Optionally set **Run** to **Minimized**. This has no visible effect, since there is no window.

### 3. Test it

Double-click the shortcut. Nothing appears on screen. Start some media, press the hotkey, and check that playback toggles. If it does not, open the log file (see above) for the reason.

You can also confirm it is running in Task Manager: look for `pythonw.exe` on the **Details** tab.

### Stopping it

There is no window to close. End it with either:

- **Task Manager:** **Details** tab, select `pythonw.exe`, then **End task**. If you run other Python GUI programs, check the **Command line** column (right-click the column header, then **Select columns**) to pick the right one.
- **Terminal:** `taskkill /im pythonw.exe /f` (this ends every `pythonw.exe` process).

### Removing it from startup

Open `shell:startup` again and delete the `media_btn` shortcut. It will not start at the next login.

### Avoid running two copies

There is no guard against duplicate instances. If a copy is already running (for example from startup) and you launch another, one key press fires two toggles, which cancels out and looks like the hotkey does nothing. Stop all copies first, then start one.

## Tests

```
python -m pytest
```
