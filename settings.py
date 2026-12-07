"""
settings.py - Load and save the user's settings.

Settings are stored in a small JSON file called "settings.json"
that lives right next to the app (main.py or BreakBuddy.exe).
"""

import json
import os
import sys

# The values we use if there is no settings file yet.
DEFAULT_SETTINGS = {
    "interval_minutes": 50,  # How often to remind the user to take a break
}

SETTINGS_FILE_NAME = "settings.json"


def get_app_folder():
    """Return the folder where the app lives.

    When we are packaged as an .exe by PyInstaller, sys.frozen is True and
    sys.executable is the path of the .exe. Otherwise we use this file's folder.
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_settings_path():
    """Full path to settings.json."""
    return os.path.join(get_app_folder(), SETTINGS_FILE_NAME)


def load_settings():
    """Read settings.json and return a dictionary.

    If the file is missing or broken, we simply return the defaults,
    so the app never crashes because of a bad settings file.
    """
    settings = dict(DEFAULT_SETTINGS)  # Start with a copy of the defaults
    try:
        with open(get_settings_path(), "r", encoding="utf-8") as file:
            saved = json.load(file)
        if isinstance(saved, dict):
            settings.update(saved)  # Saved values replace the defaults
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass  # No file yet (or unreadable) - just use the defaults

    # Make sure the interval is a sensible whole number.
    try:
        settings["interval_minutes"] = max(1, int(settings["interval_minutes"]))
    except (TypeError, ValueError):
        settings["interval_minutes"] = DEFAULT_SETTINGS["interval_minutes"]

    return settings


def save_settings(settings):
    """Write the settings dictionary to settings.json (nicely formatted)."""
    with open(get_settings_path(), "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)
