import tempfile
import unittest
from pathlib import Path

from instagram_unfollower_checker.core import build_report, diff_exports, save_snapshot
from instagram_unfollower_checker.parser import ExportData, load_snapshot_or_export


def export(followers, following):
    return ExportData(followers=frozenset(followers), following=frozenset(following))


class TestReport(unittest.TestCase):
    def setUp(self):
        self.report = build_report(
            export(
                followers={"alice_wonder", "bob_builds", "carol_codes"},
                following={"bob_builds", "carol_codes", "dave_draws"},
            )
        )

    def test_not_following_back(self):
        self.assertEqual(self.report.not_following_back, ["dave_draws"])

    def test_fans(self):
        self.assertEqual(self.report.fans, ["alice_wonder"])

    def test_mutuals(self):
        self.assertEqual(self.report.mutuals, ["bob_builds", "carol_codes"])
        self.assertEqual(self.report.to_dict()["mutuals_count"], 2)


class TestDiff(unittest.TestCase):
    def test_unfollowers_and_new_followers(self):
        old = export(
            followers={"alice_wonder", "bob_builds", "carol_codes"},
            following={"bob_builds", "dave_draws"},
        )
        new = export(
            followers={"bob_builds", "carol_codes", "erin_eats"},
            following={"bob_builds", "erin_eats"},
        )
        diff = diff_exports(old, new)
        self.assertEqual(diff.unfollowers, ["alice_wonder"])
        self.assertEqual(diff.new_followers, ["erin_eats"])
        self.assertEqual(diff.newly_followed, ["erin_eats"])
        self.assertEqual(diff.no_longer_following, ["dave_draws"])
        payload = diff.to_dict()
        self.assertEqual(payload["mutuals_count"], 2)
        self.assertEqual(payload["not_following_back"], [])
        self.assertEqual(payload["fans"], ["carol_codes"])

    def test_no_changes(self):
        data = export(followers={"alice_wonder"}, following={"alice_wonder"})
        diff = diff_exports(data, data)
        self.assertEqual(diff.unfollowers, [])
        self.assertEqual(diff.new_followers, [])


class TestSnapshot(unittest.TestCase):
    def test_snapshot_round_trip(self):
        data = export(followers={"alice_wonder"}, following={"bob_builds"})
        with tempfile.TemporaryDirectory() as tmp:
            path = save_snapshot(data, Path(tmp) / "snapshots")
            self.assertTrue(path.is_file())
            self.assertTrue(path.name.startswith("snapshot-"))
            loaded = load_snapshot_or_export(path)
            self.assertEqual(loaded, data)


if __name__ == "__main__":
    unittest.main()
