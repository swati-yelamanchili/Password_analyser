import os
import subprocess
import sys
import unittest

from password_analyser import cli


TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(TESTS_DIR)
MAIN_PATH = os.path.join(PROJECT_DIR, "main.py")


class MainTests(unittest.TestCase):
    def test_format_report_contains_expected_sections(self):
        result = cli.run_analysis("swati2024", username="swati", skip_breach_check=True)
        output = cli.format_report(result)

        self.assertIn("=== Password Analysis ===", output)
        self.assertIn("Strength score:", output)
        self.assertIn("Industry comparison (zxcvbn):", output)
        self.assertIn("Breach status:", output)
        self.assertIn("Contains personal or app-specific terms: swati", output)

    def test_script_runs_from_outside_project_directory(self):
        result = subprocess.run(
            [sys.executable, MAIN_PATH, "--skip-breach-check"],
            cwd="/tmp",
            input="password\n",
            text=True,
            capture_output=True,
        )

        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("=== Password Analysis ===", result.stdout)
        self.assertNotIn("Traceback", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
