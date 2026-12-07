# Break Buddy

## About
Windows desktop app that reminds IT people to take breaks (water, stretch, eyes).

## Tech stack
Python 3.12, CustomTkinter (UI), pystray + Pillow (system tray icon), PyInstaller (build .exe)

## Commands
- Install: pip install customtkinter pystray pillow pyinstaller
- Run: python main.py
- Build exe: pyinstaller --onefile --windowed --name BreakBuddy main.py

## Rules
- Keep code simple and well commented (beginners will read it)
- Modern dark UI, rounded buttons, friendly messages
- Save user settings in settings.json next to the app
- Test that the app runs before saying a task is done
