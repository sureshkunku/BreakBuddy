"""
Tests for tray.py

pystray.Icon is replaced with a mock, so no real tray icon appears.
"""

import queue
import unittest
from unittest.mock import patch

import tray


class IconImageTests(unittest.TestCase):

    def test_icon_image_is_64x64(self):
        image = tray.create_icon_image()
        self.assertEqual(image.size, (64, 64))
        self.assertEqual(image.mode, "RGBA")


@patch("tray.pystray.Icon")
class TrayIconTests(unittest.TestCase):

    def make_tray(self, paused=False):
        self.commands = queue.Queue()
        return tray.TrayIcon(self.commands, is_paused=lambda: paused)

    def get_menu_items(self, fake_icon_class):
        # The menu is the 4th argument given to pystray.Icon(...)
        menu = fake_icon_class.call_args.args[3]
        # Skip the separator line between Pause and Quit
        return [item for item in menu.items if item is not tray.pystray.Menu.SEPARATOR]

    def test_menu_has_show_pause_quit(self, fake_icon_class):
        self.make_tray()
        labels = [item.text for item in self.get_menu_items(fake_icon_class)]
        self.assertEqual(labels, ["Show", "Pause", "Quit"])

    def test_menu_says_resume_when_paused(self, fake_icon_class):
        self.make_tray(paused=True)
        labels = [item.text for item in self.get_menu_items(fake_icon_class)]
        self.assertIn("Resume", labels)

    def test_show_is_the_double_click_action(self, fake_icon_class):
        self.make_tray()
        show_item = self.get_menu_items(fake_icon_class)[0]
        self.assertTrue(show_item.default)

    def test_menu_clicks_send_commands(self, fake_icon_class):
        tray_icon = self.make_tray()
        tray_icon._on_show(None, None)
        tray_icon._on_pause(None, None)
        tray_icon._on_quit(None, None)
        sent = [self.commands.get_nowait() for _ in range(3)]
        self.assertEqual(sent, ["show", "pause", "quit"])

    def test_start_runs_icon_in_background_thread(self, fake_icon_class):
        tray_icon = self.make_tray()
        with patch("tray.threading.Thread") as fake_thread_class:
            tray_icon.start()
        fake_thread_class.assert_called_once_with(target=tray_icon.icon.run, daemon=True)
        fake_thread_class.return_value.start.assert_called_once()

    def test_stop_stops_icon(self, fake_icon_class):
        tray_icon = self.make_tray()
        tray_icon.stop()
        fake_icon_class.return_value.stop.assert_called_once()


if __name__ == "__main__":
    unittest.main()
