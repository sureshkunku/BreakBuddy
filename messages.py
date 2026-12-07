"""
messages.py - Friendly break messages.

Each message is a tuple of (emoji, title, text).
Feel free to add your own!
"""

import random

BREAK_MESSAGES = [
    # Drink water
    ("💧", "Time to drink some water!",
     "Your brain is about 75% water. Go grab a glass and refill it!"),
    ("💧", "Hydration break!",
     "Code compiles better when you're hydrated. Take a few sips of water."),

    # Stretch
    ("🧘", "Stand up and stretch",
     "Roll your shoulders, stretch your arms up high, and loosen your neck."),
    ("🙆", "Stretch it out!",
     "Your back has been working hard. Stand up and do a gentle stretch."),

    # Rest your eyes
    ("👀", "Rest your eyes",
     "Look at something 20 feet away for 20 seconds. Your eyes will thank you!"),
    ("😌", "Screen break!",
     "Close your eyes for a moment and take three slow, deep breaths."),

    # Walk
    ("🚶", "Take a 2-minute walk",
     "Get up and walk around for 2 minutes. The bug will still be there when you get back!"),
    ("🚶", "Move those legs!",
     "A short walk boosts your energy and focus. Go stroll for 2 minutes."),
]


def get_random_message():
    """Pick one random message from the list."""
    return random.choice(BREAK_MESSAGES)
