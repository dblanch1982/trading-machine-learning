import json
import subprocess
import sys
import unittest
from pathlib import Path

from recommendation import recommend


class RecommendationTests(unittest.TestCase):
    def test_signals(self):
        for prices, expected in [
            ([1, 2, 3, 4], "BUY"),
            ([4, 3, 2, 1], "SELL"),
            ([2, 2, 2, 2], "HOLD"),
        ]:
            with self.subTest(expected=expected):
                result = recommend({
                    "symbol": "TEST", "prices": prices,
                    "short_window": 2, "long_window": 4,
                })
                self.assertEqual(result["recommendation"], expected)

    def test_defaults_and_latest_prices(self):
        result = recommend({"symbol": "TEST", "prices": [1000] + list(range(1, 21))})
        self.assertEqual(result, {
            "symbol": "TEST", "recommendation": "BUY",
            "short_window": 5, "long_window": 20,
        })

    def test_large_prices(self):
        result = recommend({"symbol": "TEST", "prices": [1e308, 1e308, 1e308],
                            "short_window": 1, "long_window": 3})
        self.assertEqual(result["recommendation"], "HOLD")

    def test_invalid_requests(self):
        valid = {"symbol": "TEST", "prices": [1, 2, 3, 4],
                 "short_window": 2, "long_window": 4}
        for change in [
            {"symbol": ""}, {"prices": [1, 2]}, {"prices": [1, 2, 3, 0]},
            {"prices": [1, 2, 3, True]}, {"prices": [1, 2, 3, float("nan")]},
            {"prices": [1, 2, 3, float("inf")]}, {"prices": [1, 2, 3, 10**400]},
            {"short_window": True}, {"short_window": 4}, {"long_window": 0},
        ]:
            with self.subTest(change=change):
                with self.assertRaises(ValueError):
                    recommend({**valid, **change})
        with self.assertRaises(ValueError):
            recommend([])

    def test_cli_success_and_error(self):
        script = str(Path(__file__).with_name("recommendation.py"))
        request = {"symbol": "TÉST", "prices": [1, 2, 3, 4],
                   "short_window": 2, "long_window": 4}
        result = subprocess.run([sys.executable, script], input=json.dumps(request, ensure_ascii=False),
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["symbol"], "TÉST")
        self.assertEqual(json.loads(result.stdout)["recommendation"], "BUY")
        self.assertEqual(result.stderr, "")

        for invalid in ("{", json.dumps({**request, "prices": []})):
            with self.subTest(invalid=invalid):
                result = subprocess.run([sys.executable, script], input=invalid,
                                        text=True, capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("Invalid request:", result.stderr)


if __name__ == "__main__":
    unittest.main()
