import unittest
from unittest.mock import patch

from password_analyser import suggestions


class SuggestionTests(unittest.TestCase):
    def test_improve_password_uses_words_from_file(self):
        with patch.object(suggestions.random, "choice", side_effect=["potato", "theory"]):
            with patch.object(suggestions.random, "randint", return_value=42):
                improved = suggestions.improve_password("Swati")

        self.assertEqual(improved, "PotatoTheory42")
        self.assertNotIn("-", improved)
        self.assertNotIn("swati", improved.lower())

    def test_improve_password_replaces_dictionary_phrase_base(self):
        with patch.object(suggestions.random, "choice", side_effect=["potato", "theory"]):
            with patch.object(suggestions.random, "randint", return_value=42):
                improved = suggestions.improve_password(
                    "footballbaseballsoccer",
                    ["Built from multiple dictionary words"],
                )

        self.assertEqual(improved, "PotatoTheory42")

    def test_random_words_file_is_loaded(self):
        self.assertIn("potato", suggestions.SUGGESTION_WORDS)
        self.assertIn("theory", suggestions.SUGGESTION_WORDS)


if __name__ == "__main__":
    unittest.main()
