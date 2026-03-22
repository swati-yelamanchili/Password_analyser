import hashlib
import unittest
from unittest.mock import Mock, patch

from password_analyser import breach_check


class BreachCheckTests(unittest.TestCase):
    def test_returns_unavailable_when_requests_missing(self):
        with patch.object(breach_check, "requests", None):
            self.assertEqual(breach_check.check_breach("password"), -1)

    def test_returns_match_count_when_suffix_is_found(self):
        sha1 = hashlib.sha1("password".encode("utf-8")).hexdigest().upper()
        suffix = sha1[5:]

        fake_response = Mock()
        fake_response.status_code = 200
        fake_response.text = suffix + ":42\nABC:1"

        fake_requests = Mock()
        fake_requests.get.return_value = fake_response
        fake_requests.RequestException = Exception

        with patch.object(breach_check, "requests", fake_requests):
            self.assertEqual(breach_check.check_breach("password"), 42)


if __name__ == "__main__":
    unittest.main()
