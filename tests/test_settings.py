"""
Tests for settings.py

We never touch the real settings.json. Instead, mock_open() gives the code
a fake file with whatever text we want, and we check what it writes.
"""

import json
import unittest
from unittest.mock import mock_open, patch

import settings

FAKE_PATH = "C:/fake/folder/settings.json"


@patch("settings.get_settings_path", return_value=FAKE_PATH)
class LoadSettingsTests(unittest.TestCase):

    def test_missing_file_gives_defaults(self, _path):
        with patch("builtins.open", side_effect=FileNotFoundError):
            self.assertEqual(settings.load_settings(), {"interval_minutes": 50})

    def test_saved_value_is_used(self, _path):
        fake_file = mock_open(read_data='{"interval_minutes": 25}')
        with patch("builtins.open", fake_file):
            self.assertEqual(settings.load_settings()["interval_minutes"], 25)

    def test_broken_json_gives_defaults(self, _path):
        with patch("builtins.open", mock_open(read_data="{ this is not json")):
            self.assertEqual(settings.load_settings()["interval_minutes"], 50)

    def test_json_that_is_not_a_dict_gives_defaults(self, _path):
        with patch("builtins.open", mock_open(read_data="[1, 2, 3]")):
            self.assertEqual(settings.load_settings()["interval_minutes"], 50)

    def test_text_interval_gives_default(self, _path):
        with patch("builtins.open", mock_open(read_data='{"interval_minutes": "abc"}')):
            self.assertEqual(settings.load_settings()["interval_minutes"], 50)

    def test_zero_or_negative_interval_becomes_1(self, _path):
        with patch("builtins.open", mock_open(read_data='{"interval_minutes": -5}')):
            self.assertEqual(settings.load_settings()["interval_minutes"], 1)

    def test_unknown_keys_are_kept(self, _path):
        data = '{"interval_minutes": 30, "theme": "dark"}'
        with patch("builtins.open", mock_open(read_data=data)):
            self.assertEqual(settings.load_settings()["theme"], "dark")


class SaveSettingsTests(unittest.TestCase):

    @patch("settings.get_settings_path", return_value=FAKE_PATH)
    def test_save_writes_json_to_settings_path(self, _path):
        fake_file = mock_open()
        with patch("builtins.open", fake_file):
            settings.save_settings({"interval_minutes": 15})

        # The right file was opened for writing...
        fake_file.assert_called_once_with(FAKE_PATH, "w", encoding="utf-8")
        # ...and the text written to it is our settings as JSON.
        written = "".join(call.args[0] for call in fake_file().write.call_args_list)
        self.assertEqual(json.loads(written), {"interval_minutes": 15})


class AppFolderTests(unittest.TestCase):

    def test_frozen_exe_uses_exe_folder(self):
        # Pretend we are running as BreakBuddy.exe built by PyInstaller.
        with patch.object(settings.sys, "frozen", True, create=True), \
             patch.object(settings.sys, "executable", "C:/Apps/BreakBuddy/BreakBuddy.exe"):
            self.assertEqual(settings.get_app_folder(), "C:/Apps/BreakBuddy")

    def test_settings_file_is_next_to_app(self):
        with patch("settings.get_app_folder", return_value="C:/Apps/BreakBuddy"):
            path = settings.get_settings_path().replace("\\", "/")
            self.assertEqual(path, "C:/Apps/BreakBuddy/settings.json")


if __name__ == "__main__":
    unittest.main()
