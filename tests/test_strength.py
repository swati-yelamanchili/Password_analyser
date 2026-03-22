import unittest

from password_analyser.strength import analyze_password


class StrengthTests(unittest.TestCase):
    def test_common_password_scores_zero(self):
        analysis = analyze_password("password", breach_count=-1)
        self.assertEqual(analysis["score"], 0)
        self.assertIn("Matches a common password or direct variation", analysis["issues"])

    def test_date_password_is_flagged(self):
        analysis = analyze_password("20240322", breach_count=-1)
        self.assertIn("Contains a year or date", analysis["issues"])
        self.assertEqual(analysis["score"], 0)

    def test_context_password_is_flagged(self):
        analysis = analyze_password("swati2024", username="swati", breach_count=-1)
        self.assertTrue(
            any(issue.startswith("Contains personal or app-specific terms") for issue in analysis["issues"])
        )

    def test_long_passphrase_scores_high(self):
        analysis = analyze_password("correcthorsebatterystaple", breach_count=-1)
        self.assertEqual(analysis["score"], 4)
        self.assertEqual(analysis["label"], "Very strong")

    def test_dictionary_phrase_gets_warned_without_being_crushed(self):
        analysis = analyze_password("footballbaseballsoccer", breach_count=-1)
        self.assertEqual(analysis["score"], 3)
        self.assertIn("Built from multiple dictionary words", analysis["issues"])

    def test_breach_forces_lowest_score(self):
        analysis = analyze_password("RiverStoneForest99", breach_count=12)
        self.assertEqual(analysis["score"], 0)
        self.assertIn("Found in known data breaches", analysis["issues"])

    def test_short_high_entropy_password_is_not_dropped_to_weak(self):
        analysis = analyze_password("x7$P9!kLmQ2", breach_count=-1)
        self.assertEqual(analysis["score"], 3)
        self.assertEqual(analysis["label"], "Strong")
        self.assertEqual(analysis["issues"], ["Shorter than recommended"])


if __name__ == "__main__":
    unittest.main()
