"""
Tests for messages.py
"""

import unittest
from unittest.mock import patch

import messages


class MessagesTests(unittest.TestCase):

    def test_every_message_has_emoji_title_and_text(self):
        for message in messages.BREAK_MESSAGES:
            self.assertEqual(len(message), 3, message)
            for part in message:
                self.assertTrue(part.strip(), f"Empty part in {message}")

    def test_all_break_types_are_covered(self):
        # Join every title and text together and look for each break type.
        all_text = " ".join(title + " " + text
                            for _emoji, title, text in messages.BREAK_MESSAGES).lower()
        for word in ("water", "stretch", "eyes", "walk"):
            self.assertIn(word, all_text)

    def test_random_message_uses_random_choice(self):
        fake_message = ("🧪", "Fake title", "Fake text")
        # Replace random.choice so we know exactly what it "picks".
        with patch("messages.random.choice", return_value=fake_message) as fake_choice:
            self.assertEqual(messages.get_random_message(), fake_message)
        fake_choice.assert_called_once_with(messages.BREAK_MESSAGES)


if __name__ == "__main__":
    unittest.main()
