"""
tray.py - The system tray icon (the little icon near the Windows clock).

pystray runs in its own background thread. Tkinter is NOT thread-safe,
so the tray never touches the window directly. Instead, when you click a
menu item, we put a short command ("show", "pause", "quit") into a queue.
The main app checks this queue regularly and does the work itself.
"""

import threading

import pystray
from PIL import Image, ImageDraw


def create_icon_image():
    """Draw a simple tray icon with Pillow: a teal circle with a white cup.

    Drawing it in code means we don't need any image files,
    which keeps the PyInstaller build simple.
    """
    size = 64
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))  # Transparent background
    draw = ImageDraw.Draw(image)

    # Teal circle background
    draw.ellipse((2, 2, size - 2, size - 2), fill=(31, 160, 140, 255))

    # White cup body
    draw.rounded_rectangle((16, 22, 42, 48), radius=5, fill="white")
    # Cup handle
    draw.ellipse((37, 27, 50, 41), outline="white", width=4)
    # Little steam line
    draw.line((24, 12, 24, 18), fill="white", width=3)
    draw.line((32, 12, 32, 18), fill="white", width=3)

    return image


class TrayIcon:
    """Wraps a pystray icon and sends menu clicks to a queue."""

    def __init__(self, command_queue, is_paused):
        """
        command_queue - a queue.Queue the main app reads commands from
        is_paused     - a function that returns True if the timer is paused
                        (used to show "Pause" or "Resume" in the menu)
        """
        self.command_queue = command_queue
        self.is_paused = is_paused

        menu = pystray.Menu(
            # default=True means double-clicking the icon also does "Show".
            pystray.MenuItem("Show", self._on_show, default=True),
            # The text is a function, so it updates each time the menu opens.
            pystray.MenuItem(lambda item: "Resume" if self.is_paused() else "Pause",
                             self._on_pause),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._on_quit),
        )

        self.icon = pystray.Icon("BreakBuddy", create_icon_image(), "Break Buddy", menu)

    def start(self):
        """Run the tray icon in a background (daemon) thread."""
        thread = threading.Thread(target=self.icon.run, daemon=True)
        thread.start()

    def stop(self):
        """Remove the icon from the tray."""
        self.icon.stop()

    # --- Menu click handlers (these run on the tray thread!) ---
    def _on_show(self, icon, item):
        self.command_queue.put("show")

    def _on_pause(self, icon, item):
        self.command_queue.put("pause")

    def _on_quit(self, icon, item):
        self.command_queue.put("quit")
