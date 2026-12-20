import json
import tempfile
import unittest
from pathlib import Path

from instagram_unfollower_checker.parser import (
    extract_usernames,
    load_snapshot_or_export,
    parse_export_dir,
)


def entry(username, timestamp=1700000000):
    return {
        "title": "",
        "media_list_data": [],
        "string_list_data": [
            {
                "href": f"https://www.instagram.com/{username}",
                "value": username,
                "timestamp": timestamp,
            }
        ],
    }


class TestExtractUsernames(unittest.TestCase):
    def test_followers_list_format(self):
        data = [entry("alice_wonder"), entry("Bob_Builds")]
        self.assertEqual(extract_usernames(data), {"alice_wonder", "bob_builds"})

    def test_following_relationships_format(self):
        data = {"relationships_following": [entry("carol_codes"), entry("dave_draws")]}
        self.assertEqual(extract_usernames(data), {"carol_codes", "dave_draws"})

    def test_plain_list_of_usernames_fallback(self):
        self.assertEqual(
            extract_usernames(["@erin_eats", " frank_films ", ""]),
            {"erin_eats", "frank_films"},
        )

    def test_empty_and_garbage(self):
        self.assertEqual(extract_usernames([]), set())
        self.assertEqual(extract_usernames(None), set())
        self.assertEqual(extract_usernames([{"string_list_data": []}]), set())


class TestParseExportDir(unittest.TestCase):
    def test_parses_sample_style_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "followers_1.json").write_text(
                json.dumps([entry("alice_wonder"), entry("bob_builds")])
            )
            (root / "following.json").write_text(
                json.dumps({"relationships_following": [entry("bob_builds")]})
            )
            data = parse_export_dir(root)
            self.assertEqual(data.followers, frozenset({"alice_wonder", "bob_builds"}))
            self.assertEqual(data.following, frozenset({"bob_builds"}))

    def test_parses_nested_official_layout_and_split_followers(self):
        with tempfile.TemporaryDirectory() as tmp:
            nested = Path(tmp) / "connections" / "followers_and_following"
            nested.mkdir(parents=True)
            (nested / "followers_1.json").write_text(json.dumps([entry("alice_wonder")]))
            (nested / "followers_2.json").write_text(json.dumps([entry("bob_builds")]))
            (nested / "following.json").write_text(
                json.dumps({"relationships_following": [entry("carol_codes")]})
            )
            data = parse_export_dir(tmp)
            self.assertEqual(data.followers, frozenset({"alice_wonder", "bob_builds"}))
            self.assertEqual(data.following, frozenset({"carol_codes"}))

    def test_missing_export_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                parse_export_dir(tmp)

    def test_load_snapshot_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot-20260101-000000.json"
            path.write_text(
                json.dumps(
                    {
                        "created_at": "2026-01-01T00:00:00+00:00",
                        "followers": ["alice_wonder"],
                        "following": ["bob_builds"],
                    }
                )
            )
            data = load_snapshot_or_export(path)
            self.assertEqual(data.followers, frozenset({"alice_wonder"}))
            self.assertEqual(data.following, frozenset({"bob_builds"}))


if __name__ == "__main__":
    unittest.main()
