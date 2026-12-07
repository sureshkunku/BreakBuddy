"""
test_main.py - Start Break Buddy in TEST MODE (a popup every 2 seconds).

Run with:  python test_main.py
Build exe: pyinstaller --onefile --windowed --name BreakBuddy_Test test_main.py

This is the same as "python main.py --test", but it doesn't need --test,
so the built BreakBuddy_Test.exe works by just double-clicking it.
"""

from app import BreakBuddyApp

if __name__ == "__main__":
    app = BreakBuddyApp(test_mode=True)
    app.mainloop()
