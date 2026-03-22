import os
import subprocess
import sys
import unittest

from password_analyser.patterns import (
    build_context_terms,
    find_context_matches,
    is_blocklisted_password,
    is_keyboard_pattern,
    is_sequence,
    is_year_or_date,
)

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(TESTS_DIR)


class PatternTests(unittest.TestCase):
    def test_blocklist_detects_exact_leetspeak_password(self):
        self.assertTrue(is_blocklisted_password("p@ssw0rd"))

    def test_keyboard_pattern_detects_qwerty(self):
        self.assertTrue(is_keyboard_pattern("qwerty123"))

    def test_sequence_detects_descending_numbers(self):
        self.assertTrue(is_sequence("987654"))

    def test_sequence_ignores_short_run_inside_complex_password(self):
        self.assertFalse(is_sequence("x7$P9!kLmQ2"))

    def test_year_or_date_detects_numeric_date(self):
        self.assertTrue(is_year_or_date("20240322"))

    def test_context_terms_detect_username(self):
        terms = build_context_terms(username="swati", email="swati@example.com")
        matches = find_context_matches("swati2024", terms)
        self.assertIn("swati", matches)

    def test_patterns_module_loads_wordlist_outside_project_directory(self):
        code = (
            "import sys; "
            f"sys.path.insert(0, {PROJECT_DIR!r}); "
            "from password_analyser import patterns; "
            "print(len(patterns.words) > 0)"
        )
        result = subprocess.run(
            [sys.executable, "-c", code],
            cwd="/tmp",
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout.strip(), "True")


if __name__ == "__main__":
    unittest.main()
