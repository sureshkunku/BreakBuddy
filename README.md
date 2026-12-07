# ☕ Break Buddy

A friendly Windows desktop app that reminds people who work at a computer all day to take
short breaks: drink water, stretch, rest their eyes, or take a short walk.

Every 50 minutes (you can change this), a popup appears on top of all your windows with a
random break tip.

## Features

- **Break reminders:** a popup on top of every other window shows a random message:
  - 💧 Drink some water
  - 🧘 Stand up and stretch
  - 👀 Rest your eyes (look 20 feet away for 20 seconds)
  - 🚶 Take a 2-minute walk
- **Done / Snooze:** click **Done ✓** to start a new full interval, or **Snooze 5 min** for a
  little more time.
- **Main window:** a big countdown timer, a **Start/Stop** button, and a setting to choose how
  often you're reminded (1–240 minutes).
- **System tray icon:** right-click it for **Show**, **Pause / Resume** and **Quit**. Closing the
  main window keeps Break Buddy running in the tray.
- **Remembers your settings:** your interval is saved in `settings.json` next to the app.
- **Dark design:** dark theme with rounded buttons.

## Requirements

- Windows 10 or 11
- Python 3.12

## Getting started

1. Clone the project:
   ```
   git clone git@github.com:sureshkunku/BreakBuddy.git
   cd BreakBuddy
   ```
2. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
3. Run the app:
   ```
   python main.py
   ```

## Test mode

Don't want to wait 50 minutes to see a popup? Run test mode, which shows a popup every
**2 seconds** (Snooze waits 5 seconds):

```
python main.py --test
```

or

```
python test_main.py
```

Test mode doesn't change your saved settings.

## Running tests

The unit tests are in the `tests/` folder. They use fake (mock) windows, files and tray icons,
so no window opens and your real `settings.json` is never touched:

```
python -m unittest -v
```

## Build a Windows .exe

Use PyInstaller to make a single `.exe` file that runs without Python installed:

```
pyinstaller --onefile --windowed --name BreakBuddy main.py
```

The app will be in `dist\BreakBuddy.exe`.

To build a test version that shows popups every 2 seconds when you double-click it:

```
pyinstaller --onefile --windowed --name BreakBuddy_Test test_main.py
```

> **Tip:** a single-file `.exe` takes a few seconds to open the first time, because it unpacks
> itself before starting.

## Project structure

| File | What it does |
|---|---|
| `main.py` | Starts the app (add `--test` for test mode) |
| `test_main.py` | Starts the app in test mode (used for `BreakBuddy_Test.exe`) |
| `app.py` | Main window and countdown timer |
| `popup.py` | The always-on-top break reminder popup |
| `tray.py` | System tray icon and its menu |
| `messages.py` | The list of break messages (add your own!) |
| `settings.py` | Loads and saves `settings.json` |
| `requirements.txt` | Python libraries the app needs |
| `tests/` | Unit tests with mock data (`python -m unittest -v`) |

## How it works (for beginners)

- **The timer** uses Tkinter's `after()` to run a small function once every second, so it
  doesn't need threads.
- **The tray icon** (pystray) runs in a background thread. Tkinter isn't thread-safe, so tray
  clicks put a command into a queue, and the main window reads that queue every 200 ms.
- **The popup** uses `-topmost` so it appears above every other window.

## Customize

- **Add messages:** edit the `BREAK_MESSAGES` list in `messages.py`.
- **Change the snooze time:** edit `SNOOZE_SECONDS` in `app.py`.
- **Change the test-mode timing:** edit `TEST_INTERVAL_SECONDS` and `TEST_SNOOZE_SECONDS` in
  `app.py`.

## Built with

- [Python 3.12](https://www.python.org/)
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) for the window and buttons
- [pystray](https://github.com/moses-palmer/pystray) for the system tray icon
- [Pillow](https://python-pillow.org/) to draw the tray icon
- [PyInstaller](https://pyinstaller.org/) to build the `.exe`
