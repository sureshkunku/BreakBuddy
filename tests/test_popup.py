"""
Tests for popup.py

We build a BreakPopup without running __init__ (so no window opens)
and check that its buttons call the right functions.
"""

import unittest
from unittest.mock import MagicMock

from popup import BreakPopup


def make_fake_popup():
    fake = BreakPopup.__new__(BreakPopup)  # Skips __init__, so no window opens
    fake.on_done = MagicMock()
    fake.on_snooze = MagicMock()
    fake.destroy = MagicMock()
    fake.winfo_exists = MagicMock(return_value=True)
    fake.deiconify = MagicMock()
    fake.lift = MagicMock()
    fake.attributes = MagicMock()
    fake.focus_force = MagicMock()
    return fake


class BreakPopupTests(unittest.TestCase):

    def test_done_closes_popup_and_calls_on_done(self):
        fake = make_fake_popup()
        fake._done_clicked()
        fake.destroy.assert_called_once()
        fake.on_done.assert_called_once()
        fake.on_snooze.assert_not_called()

    def test_snooze_closes_popup_and_calls_on_snooze(self):
        fake = make_fake_popup()
        fake._snooze_clicked()
        fake.destroy.assert_called_once()
        fake.on_snooze.assert_called_once()
        fake.on_done.assert_not_called()

    def test_bring_to_front_keeps_popup_on_top(self):
        fake = make_fake_popup()
        fake._bring_to_front()
        fake.attributes.assert_called_with("-topmost", True)
        fake.lift.assert_called_once()

    def test_bring_to_front_skips_closed_popup(self):
        fake = make_fake_popup()
        fake.winfo_exists.return_value = False
        fake._bring_to_front()  # Must not crash
        fake.lift.assert_not_called()


if __name__ == "__main__":
    unittest.main()
