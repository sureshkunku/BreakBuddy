"""
popup.py - The break reminder popup.

This is a small window that appears on top of ALL other windows
with a friendly message and two buttons: "Done" and "Snooze 5 min".
"""

import customtkinter as ctk

from messages import get_random_message


class BreakPopup(ctk.CTkToplevel):
    """A friendly always-on-top reminder window."""

    WIDTH = 420
    HEIGHT = 280

    def __init__(self, master, on_done, on_snooze):
        """
        master    - the main app window
        on_done   - function to call when the user clicks "Done"
        on_snooze - function to call when the user clicks "Snooze 5 min"
        """
        super().__init__(master)
        self.on_done = on_done
        self.on_snooze = on_snooze

        self.title("Break Buddy - Break time!")
        self.resizable(False, False)
        self._center_on_screen()

        # Pick a random message to show.
        emoji, title, text = get_random_message()

        # --- Message area ---
        ctk.CTkLabel(self, text=emoji, font=ctk.CTkFont(size=48)).pack(pady=(20, 0))
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(5, 5))
        ctk.CTkLabel(self, text=text, font=ctk.CTkFont(size=14),
                     wraplength=360, justify="center").pack(padx=20)

        # --- Buttons ---
        button_row = ctk.CTkFrame(self, fg_color="transparent")
        button_row.pack(pady=20)

        ctk.CTkButton(button_row, text="Done ✓", width=140, height=40, corner_radius=20,
                      fg_color="#2e9e5b", hover_color="#247a47",
                      font=ctk.CTkFont(size=15, weight="bold"),
                      command=self._done_clicked).pack(side="left", padx=8)

        ctk.CTkButton(button_row, text="Snooze 5 min", width=140, height=40, corner_radius=20,
                      fg_color="#555555", hover_color="#444444",
                      font=ctk.CTkFont(size=15),
                      command=self._snooze_clicked).pack(side="left", padx=8)

        # Clicking the window's X counts as "Done".
        self.protocol("WM_DELETE_WINDOW", self._done_clicked)

        # Keep the popup on top of every other window and grab attention.
        self.attributes("-topmost", True)
        # CustomTkinter sets up the window a moment later, so we bring it
        # to the front again after a short delay to be sure it's visible.
        self.after(200, self._bring_to_front)

    def _center_on_screen(self):
        """Place the popup in the middle of the screen."""
        x = (self.winfo_screenwidth() - self.WIDTH) // 2
        y = (self.winfo_screenheight() - self.HEIGHT) // 2
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}+{x}+{y}")

    def _bring_to_front(self):
        if not self.winfo_exists():
            return  # The popup was already closed
        self.deiconify()
        self.lift()
        self.attributes("-topmost", True)
        self.focus_force()

    def _done_clicked(self):
        self.destroy()
        self.on_done()

    def _snooze_clicked(self):
        self.destroy()
        self.on_snooze()
