"""
Tests for app.py (the timer and the main window logic).

We do NOT open a real window. make_fake_app() builds a BreakBuddyApp object
without running its __init__, and gives it MagicMock "widgets" instead of
real labels and buttons. Then we call the methods and check the results.
"""

import queue
import unittest
from unittest.mock import MagicMock, patch

import app
from app import BreakBuddyApp


def make_fake_app(interval_seconds=50 * 60, seconds_left=None, state="running"):
    """Create a BreakBuddyApp without creating a real window."""
    fake = BreakBuddyApp.__new__(BreakBuddyApp)  # Skips __init__, so no window opens

    # Timer state (mock data)
    fake.settings = {"interval_minutes": interval_seconds // 60}
    fake.interval_seconds = interval_seconds
    fake.snooze_seconds = app.SNOOZE_SECONDS
    fake.seconds_left = interval_seconds if seconds_left is None else seconds_left
    fake.timer_state = state
    fake.popup = None

    # Fake widgets: MagicMock accepts any call and remembers it
    fake.countdown_label = MagicMock()
    fake.status_label = MagicMock()
    fake.start_stop_button = MagicMock()
    fake.interval_entry = MagicMock()
    fake.settings_message = MagicMock()

    # Fake window methods and tray
    fake.after = MagicMock()
    fake.withdraw = MagicMock()
    fake.deiconify = MagicMock()
    fake.lift = MagicMock()
    fake.focus_force = MagicMock()
    fake.destroy = MagicMock()
    fake.tray = MagicMock()
    fake.tray_commands = queue.Queue()
    return fake


def last_text(fake_widget):
    """The text= value from the last .configure() call on a fake widget."""
    return fake_widget.configure.call_args.kwargs["text"]


class TickTests(unittest.TestCase):

    def test_tick_counts_down_one_second(self):
        fake = make_fake_app(seconds_left=100)
        fake.tick()
        self.assertEqual(fake.seconds_left, 99)
        self.assertEqual(last_text(fake.countdown_label), "01:39")

    def test_tick_schedules_next_tick(self):
        fake = make_fake_app()
        fake.tick()
        fake.after.assert_called_once_with(1000, fake.tick)

    def test_tick_does_nothing_when_paused(self):
        for state in ("paused", "stopped", "break"):
            fake = make_fake_app(seconds_left=100, state=state)
            fake.tick()
            self.assertEqual(fake.seconds_left, 100, state)

    @patch("app.BreakPopup")
    def test_popup_shows_when_time_is_up(self, fake_popup_class):
        fake = make_fake_app(seconds_left=1)
        fake.tick()
        self.assertEqual(fake.seconds_left, 0)
        self.assertEqual(fake.timer_state, "break")
        fake_popup_class.assert_called_once_with(
            fake, on_done=fake.break_done, on_snooze=fake.break_snoozed)


class PopupTests(unittest.TestCase):

    @patch("app.BreakPopup")
    def test_only_one_popup_at_a_time(self, fake_popup_class):
        fake = make_fake_app()
        fake.show_break_popup()
        fake.show_break_popup()
        self.assertEqual(fake_popup_class.call_count, 1)

    def test_done_starts_full_interval(self):
        fake = make_fake_app(interval_seconds=3000, seconds_left=0, state="break")
        fake.popup = MagicMock()
        fake.break_done()
        self.assertEqual(fake.seconds_left, 3000)
        self.assertEqual(fake.timer_state, "running")
        self.assertIsNone(fake.popup)

    def test_snooze_waits_5_minutes(self):
        fake = make_fake_app(seconds_left=0, state="break")
        fake.break_snoozed()
        self.assertEqual(fake.seconds_left, 5 * 60)
        self.assertEqual(fake.timer_state, "running")
        self.assertEqual(last_text(fake.countdown_label), "05:00")


class StartStopPauseTests(unittest.TestCase):

    def test_stop_resets_timer(self):
        fake = make_fake_app(interval_seconds=3000, seconds_left=1234)
        fake.toggle_start_stop()
        self.assertEqual(fake.timer_state, "stopped")
        self.assertEqual(fake.seconds_left, 3000)
        self.assertEqual(last_text(fake.start_stop_button), "Start")

    def test_stop_closes_open_popup(self):
        fake = make_fake_app(state="break")
        fake_popup = MagicMock()
        fake.popup = fake_popup
        fake.toggle_start_stop()
        fake_popup.destroy.assert_called_once()
        self.assertIsNone(fake.popup)

    def test_start_runs_timer(self):
        fake = make_fake_app(state="stopped")
        fake.toggle_start_stop()
        self.assertEqual(fake.timer_state, "running")
        self.assertEqual(last_text(fake.start_stop_button), "Stop")

    def test_pause_keeps_time_left(self):
        fake = make_fake_app(seconds_left=1234)
        fake.toggle_pause()
        self.assertEqual(fake.timer_state, "paused")
        self.assertTrue(fake.is_paused())
        self.assertEqual(fake.seconds_left, 1234)

    def test_resume_after_pause(self):
        fake = make_fake_app(state="paused")
        fake.toggle_pause()
        self.assertEqual(fake.timer_state, "running")
        self.assertFalse(fake.is_paused())

    def test_pause_does_nothing_during_break(self):
        fake = make_fake_app(state="break")
        fake.toggle_pause()
        self.assertEqual(fake.timer_state, "break")


class SaveIntervalTests(unittest.TestCase):

    @patch("app.save_settings")
    def test_valid_interval_is_saved_and_used(self, fake_save):
        fake = make_fake_app()
        fake.interval_entry.get.return_value = " 25 "
        fake.save_interval()
        fake_save.assert_called_once_with({"interval_minutes": 25})
        self.assertEqual(fake.interval_seconds, 25 * 60)
        self.assertEqual(fake.seconds_left, 25 * 60)
        self.assertIn("Saved!", last_text(fake.settings_message))

    @patch("app.save_settings")
    def test_bad_input_is_rejected(self, fake_save):
        for bad in ("abc", "", "0", "241", "-5", "2.5"):
            fake = make_fake_app(interval_seconds=3000)
            fake.interval_entry.get.return_value = bad
            fake.save_interval()
            self.assertEqual(fake.interval_seconds, 3000, bad)
            self.assertIn("whole number", last_text(fake.settings_message))
        fake_save.assert_not_called()

    @patch("app.save_settings", side_effect=OSError("disk full"))
    def test_save_error_shows_message(self, _fake_save):
        fake = make_fake_app(interval_seconds=3000)
        fake.interval_entry.get.return_value = "10"
        fake.save_interval()
        self.assertIn("Could not save", last_text(fake.settings_message))
        self.assertEqual(fake.interval_seconds, 3000)  # Old interval kept


class TrayCommandTests(unittest.TestCase):

    def test_show_command_shows_window(self):
        fake = make_fake_app()
        fake.tray_commands.put("show")
        fake.check_tray_commands()
        fake.deiconify.assert_called_once()
        fake.after.assert_called_once_with(200, fake.check_tray_commands)

    def test_pause_command_pauses(self):
        fake = make_fake_app()
        fake.tray_commands.put("pause")
        fake.check_tray_commands()
        self.assertEqual(fake.timer_state, "paused")

    def test_quit_command_stops_tray_and_closes(self):
        fake = make_fake_app()
        fake.tray_commands.put("quit")
        fake.check_tray_commands()
        fake.tray.stop.assert_called_once()
        fake.destroy.assert_called_once()
        fake.after.assert_not_called()  # No more checking after quitting

    def test_close_button_hides_window(self):
        fake = make_fake_app()
        fake.hide_window()
        fake.withdraw.assert_called_once()


class StartupTests(unittest.TestCase):
    """Run the real __init__, but with the window, tray and settings mocked."""

    def _make_app(self, test_mode):
        with patch("app.ctk.CTk.__init__", return_value=None), \
             patch.object(BreakBuddyApp, "title"), \
             patch.object(BreakBuddyApp, "geometry"), \
             patch.object(BreakBuddyApp, "resizable"), \
             patch.object(BreakBuddyApp, "protocol"), \
             patch.object(BreakBuddyApp, "after"), \
             patch.object(BreakBuddyApp, "_build_ui"), \
             patch.object(BreakBuddyApp, "_update_display"), \
             patch("app.ctk.set_appearance_mode"), \
             patch("app.ctk.set_default_color_theme"), \
             patch("app.load_settings", return_value={"interval_minutes": 30}), \
             patch("app.TrayIcon") as fake_tray_class:
            new_app = BreakBuddyApp(test_mode=test_mode)
        return new_app, fake_tray_class

    def test_normal_mode_uses_saved_interval(self):
        new_app, fake_tray_class = self._make_app(test_mode=False)
        self.assertEqual(new_app.interval_seconds, 30 * 60)
        self.assertEqual(new_app.snooze_seconds, 5 * 60)
        self.assertEqual(new_app.timer_state, "running")
        fake_tray_class.return_value.start.assert_called_once()

    def test_test_mode_uses_2_seconds(self):
        new_app, _ = self._make_app(test_mode=True)
        self.assertEqual(new_app.interval_seconds, 2)
        self.assertEqual(new_app.snooze_seconds, 5)


if __name__ == "__main__":
    unittest.main()
