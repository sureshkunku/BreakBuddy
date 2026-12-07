"""
main.py - Start Break Buddy.

Run with:  python main.py
Test mode: python main.py --test   (a popup every 2 seconds, to try it out)
"""

import sys

from app import BreakBuddyApp

if __name__ == "__main__":
    test_mode = "--test" in sys.argv  # True if you typed --test
    app = BreakBuddyApp(test_mode=test_mode)
    app.mainloop()  # Keeps the window open and responding until you Quit
