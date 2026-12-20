import contextlib
import io
import json
import unittest
from pathlib import Path

from instagram_unfollower_checker.cli import main

SAMPLE_EXPORT = Path(__file__).resolve().parent.parent / "sample_export"


def run_cli(*argv):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = main(list(argv))
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def test_demo_runs_and_shows_not_following_back(self):
        code, out = run_cli("demo")
        self.assertEqual(code, 0)
        self.assertIn("ivan_invents", out)
        self.assertIn("Mutuals", out)

    def test_demo_json(self):
        code, out = run_cli("demo", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["followers_count"], 8)
        self.assertEqual(
            payload["not_following_back"],
            ["ivan_invents", "judy_jogs", "karl_kicks"],
        )

    def test_report_on_sample_export(self):
        code, out = run_cli("report", str(SAMPLE_EXPORT), "--json")
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["mutuals_count"], 4)
        self.assertIn("alice_wonder", payload["fans"])

    def test_compare_sample_with_itself(self):
        code, out = run_cli(
            "compare", str(SAMPLE_EXPORT), str(SAMPLE_EXPORT), "--json"
        )
        self.assertEqual(code, 0)
        payload = json.loads(out)
        self.assertEqual(payload["unfollowers"], [])
        self.assertEqual(payload["new_followers"], [])


if __name__ == "__main__":
    unittest.main()
