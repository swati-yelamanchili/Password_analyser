import unittest
from unittest.mock import patch

from password_analyser.industry_compare import analyze_with_industry_model, compare_scores


class IndustryCompareTests(unittest.TestCase):
    def test_industry_model_is_available(self):
        result = analyze_with_industry_model("password")
        self.assertTrue(result["available"])
        self.assertEqual(result["score"], 0)

    def test_compare_scores_reports_stricter(self):
        message = compare_scores(1, 3)
        self.assertEqual(message, "Your analyser is stricter by 2 points.")

    def test_compare_scores_reports_agreement(self):
        message = compare_scores(2, 2)
        self.assertEqual(message, "Both models agree on the overall strength tier.")

    def test_industry_model_handles_runtime_error(self):
        def broken_zxcvbn(password, user_inputs=None):
            raise RuntimeError("boom")

        with patch("password_analyser.industry_compare.load_zxcvbn", return_value=broken_zxcvbn):
            result = analyze_with_industry_model("password")

        self.assertFalse(result["available"])
        self.assertIn("zxcvbn analysis failed", result["message"])
        self.assertIn("boom", result["message"])

    def test_industry_model_handles_partial_result(self):
        def partial_zxcvbn(password, user_inputs=None):
            return {
                "score": "4",
            }

        with patch("password_analyser.industry_compare.load_zxcvbn", return_value=partial_zxcvbn):
            result = analyze_with_industry_model("password")

        self.assertTrue(result["available"])
        self.assertEqual(result["score"], 4)
        self.assertEqual(result["label"], "Very strong")
        self.assertEqual(result["warning"], "No specific warning.")
        self.assertEqual(result["suggestions"], [])
        self.assertEqual(result["patterns"], [])
        self.assertEqual(result["crack_estimate"], "Unavailable")


if __name__ == "__main__":
    unittest.main()
