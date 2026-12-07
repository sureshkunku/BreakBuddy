"""
app.py - The main Break Buddy window and the countdown timer.

The timer does NOT use threads. Instead, Tkinter's after() method calls
our tick() function once every second, and tick() counts down by one.
"""

import queue

import customtkinter as ctk

from popup import BreakPopup
from settings import load_settings, save_settings
from tray import TrayIcon

SNOOZE_SECONDS = 5 * 60   # "Snooze 5 min"

# Test mode (python main.py --test): popups come very quickly.
TEST_INTERVAL_SECONDS = 2  # A popup 2 seconds after each Done
TEST_SNOOZE_SECONDS = 5    # Snooze lasts 5 seconds instead of 5 minutes
MIN_INTERVAL = 1          # Smallest allowed interval (minutes)
MAX_INTERVAL = 240        # Largest allowed interval (minutes)

# Colors used in the UI
GREEN = "#2e9e5b"
GREEN_HOVER = "#247a47"
RED = "#c0392b"
RED_HOVER = "#962d22"

# The timer can be in one of these states:
#   "running" - counting down
#   "paused"  - paused from the tray, keeps the time left
#   "stopped" - stopped with the Stop button, time is reset
#   "break"   - the reminder popup is showing
STATUS_TEXT = {
    "running": "⏳ Running - next break in:",
    "paused": "⏸ Paused",
    "stopped": "⏹ Stopped",
    "break": "☕ Break time!",
}


class BreakBuddyApp(ctk.CTk):
    """The main window."""

    def __init__(self, test_mode=False):
        """test_mode=True shows a popup every few seconds (for trying the app out)."""
        super().__init__()

        # --- Look and feel ---
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        self.title("Break Buddy (TEST MODE)" if test_mode else "Break Buddy")
        self.geometry("380x480")
        self.resizable(False, False)

        # --- Settings and timer state ---
        self.settings = load_settings()
        if test_mode:
            # Fast timings so you can see the popups right away.
            # (Nothing is saved, so your real settings stay the same.)
            self.interval_seconds = TEST_INTERVAL_SECONDS
            self.snooze_seconds = TEST_SNOOZE_SECONDS
        else:
            self.interval_seconds = self.settings["interval_minutes"] * 60
            self.snooze_seconds = SNOOZE_SECONDS
        self.seconds_left = self.interval_seconds
        self.timer_state = "running"   # Start counting as soon as the app opens
        self.popup = None        # The reminder popup (when it is open)

        self._build_ui()
        self._update_display()

        # --- System tray icon ---
        # The tray talks to us through this queue (see tray.py for why).
        self.tray_commands = queue.Queue()
        self.tray = TrayIcon(self.tray_commands, is_paused=self.is_paused)
        self.tray.start()

        # Clicking the window's X hides it to the tray instead of quitting.
        self.protocol("WM_DELETE_WINDOW", self.hide_window)

        # Start the two repeating loops.
        self.after(1000, self.tick)
        self.after(200, self.check_tray_commands)

    # ------------------------------------------------------------------
    # Building the window
    # ------------------------------------------------------------------
    def _build_ui(self):
        # Title and a friendly subtitle
        ctk.CTkLabel(self, text="☕ Break Buddy",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(pady=(25, 0))
        ctk.CTkLabel(self, text="Your friendly reminder to take care of yourself",
                     font=ctk.CTkFont(size=13), text_color="gray70").pack(pady=(2, 15))

        # Status line ("Running - next break in:")
        self.status_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=14))
        self.status_label.pack()

        # Big countdown clock
        self.countdown_label = ctk.CTkLabel(self, text="00:00",
                                            font=ctk.CTkFont(size=64, weight="bold"))
        self.countdown_label.pack(pady=(0, 10))

        # Start / Stop button (its text and color change with the state)
        self.start_stop_button = ctk.CTkButton(self, text="Stop", width=200, height=44,
                                               corner_radius=22,
                                               font=ctk.CTkFont(size=16, weight="bold"),
                                               command=self.toggle_start_stop)
        self.start_stop_button.pack(pady=(0, 20))

        # --- Settings section ---
        settings_frame = ctk.CTkFrame(self, corner_radius=15)
        settings_frame.pack(padx=25, fill="x")

        ctk.CTkLabel(settings_frame, text="⚙ Settings",
                     font=ctk.CTkFont(size=15, weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))

        row = ctk.CTkFrame(settings_frame, fg_color="transparent")
        row.pack(padx=15, pady=5, fill="x")

        ctk.CTkLabel(row, text="Remind me every").pack(side="left")
        self.interval_entry = ctk.CTkEntry(row, width=55, justify="center", corner_radius=10)
        self.interval_entry.insert(0, str(self.settings["interval_minutes"]))
        self.interval_entry.pack(side="left", padx=6)
        ctk.CTkLabel(row, text="min").pack(side="left")

        ctk.CTkButton(row, text="Save", width=70, corner_radius=15,
                      command=self.save_interval).pack(side="right")
        # Pressing Enter in the box also saves.
        self.interval_entry.bind("<Return>", lambda event: self.save_interval())

        # Small message under the settings ("Saved!" or an error)
        self.settings_message = ctk.CTkLabel(settings_frame, text="", font=ctk.CTkFont(size=12))
        self.settings_message.pack(pady=(0, 8))

        # Hint at the bottom
        ctk.CTkLabel(self, text="Closing this window keeps Break Buddy running in the tray.",
                     font=ctk.CTkFont(size=11), text_color="gray60").pack(side="bottom", pady=10)

    # ------------------------------------------------------------------
    # Timer
    # ------------------------------------------------------------------
    def tick(self):
        """Called once every second."""
        if self.timer_state == "running":
            self.seconds_left -= 1
            if self.seconds_left <= 0:
                self.seconds_left = 0
                self.show_break_popup()
            self._update_display()

        # Schedule the next tick in 1 second.
        self.after(1000, self.tick)

    def _update_display(self):
        """Refresh the countdown, status text, and Start/Stop button."""
        minutes, seconds = divmod(self.seconds_left, 60)
        self.countdown_label.configure(text=f"{minutes:02d}:{seconds:02d}")
        self.status_label.configure(text=STATUS_TEXT[self.timer_state])

        if self.timer_state in ("running", "break"):
            self.start_stop_button.configure(text="Stop", fg_color=RED, hover_color=RED_HOVER)
        else:
            self.start_stop_button.configure(text="Start", fg_color=GREEN, hover_color=GREEN_HOVER)

    def toggle_start_stop(self):
        """Start button: start counting. Stop button: stop and reset."""
        if self.timer_state in ("running", "break"):
            self.close_popup()
            self.timer_state = "stopped"
            self.seconds_left = self.interval_seconds
        else:
            # From "stopped" or "paused" we (re)start counting.
            self.timer_state = "running"
        self._update_display()

    def is_paused(self):
        """Used by the tray menu to show "Pause" or "Resume"."""
        return self.timer_state in ("paused", "stopped")

    def toggle_pause(self):
        """Tray menu Pause/Resume: pause keeps the time left."""
        if self.timer_state == "running":
            self.timer_state = "paused"
        elif self.timer_state in ("paused", "stopped"):
            self.timer_state = "running"
        # While the break popup is open, Pause does nothing.
        self._update_display()

    # ------------------------------------------------------------------
    # Break popup
    # ------------------------------------------------------------------
    def show_break_popup(self):
        self.timer_state = "break"
        if self.popup is None:  # Only ever one popup at a time
            self.popup = BreakPopup(self, on_done=self.break_done, on_snooze=self.break_snoozed)

    def close_popup(self):
        if self.popup is not None:
            self.popup.destroy()
            self.popup = None

    def break_done(self):
        """User took the break - start a fresh full interval."""
        self.popup = None
        self.seconds_left = self.interval_seconds
        self.timer_state = "running"
        self._update_display()

    def break_snoozed(self):
        """User wants 5 more minutes."""
        self.popup = None
        self.seconds_left = self.snooze_seconds
        self.timer_state = "running"
        self._update_display()

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------
    def save_interval(self):
        """Check the number the user typed, then save it."""
        text = self.interval_entry.get().strip()
        if not text.isdigit() or not (MIN_INTERVAL <= int(text) <= MAX_INTERVAL):
            self.settings_message.configure(
                text=f"Please enter a whole number from {MIN_INTERVAL} to {MAX_INTERVAL}.",
                text_color="#ff6b6b")
            return

        minutes = int(text)
        self.settings["interval_minutes"] = minutes
        try:
            save_settings(self.settings)
        except OSError:
            self.settings_message.configure(text="Oops! Could not save settings.json.",
                                            text_color="#ff6b6b")
            return

        # Use the new interval right away and restart the countdown.
        self.interval_seconds = minutes * 60
        self.seconds_left = self.interval_seconds
        self.settings_message.configure(text=f"Saved! Reminding you every {minutes} min. ✓",
                                        text_color="#5ee08f")
        self._update_display()

    # ------------------------------------------------------------------
    # Window + tray
    # ------------------------------------------------------------------
    def hide_window(self):
        """Hide the main window (the app keeps running in the tray)."""
        self.withdraw()

    def show_window(self):
        """Bring the main window back."""
        self.deiconify()
        self.lift()
        self.focus_force()

    def check_tray_commands(self):
        """Handle any tray menu clicks (runs on the main thread)."""
        while not self.tray_commands.empty():
            command = self.tray_commands.get()
            if command == "show":
                self.show_window()
            elif command == "pause":
                self.toggle_pause()
            elif command == "quit":
                self.quit_app()
                return  # The window is gone - stop checking
        self.after(200, self.check_tray_commands)

    def quit_app(self):
        """Remove the tray icon and close everything."""
        self.tray.stop()
        self.destroy()
