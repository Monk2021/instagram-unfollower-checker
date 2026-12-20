"""Parsers for Instagram's official "Download your information" export.

Only local JSON files from the official export are read. This module makes
no network requests and never logs in to Instagram.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class ExportData:
    followers: frozenset[str]
    following: frozenset[str]

    def to_dict(self) -> dict[str, list[str]]:
        return {
            "followers": sorted(self.followers),
            "following": sorted(self.following),
        }


def _clean(username: Any) -> str | None:
    if not isinstance(username, str):
        return None
    name = username.strip().lstrip("@").lower()
    return name or None


def extract_usernames(data: Any) -> set[str]:
    """Extract usernames from any supported export shape.

    Supported shapes:
    - followers_1.json: a list of entries, each with ``string_list_data``
      items containing ``value`` (username), ``href`` and ``timestamp``.
    - following.json: ``{"relationships_following": [ ...same entries... ]}``
      (also ``relationships_followers``).
    - A plain list of username strings: ``["alice", "bob"]``.
    - A list of simple dicts: ``[{"value": "alice"}, {"username": "bob"}]``.
    """
    usernames: set[str] = set()

    if isinstance(data, dict):
        # relationships_following / relationships_followers wrappers.
        for key in ("relationships_following", "relationships_followers"):
            if key in data:
                return extract_usernames(data[key])
        # Snapshot shape: {"followers": [...], "following": [...]} is handled
        # by load_snapshot_or_export; a bare username dict is handled below.
        for key in ("value", "username", "title"):
            name = _clean(data.get(key))
            if name:
                # "title" in real exports is usually empty; only use it when
                # there is no string_list_data to prefer.
                if key != "title" or not data.get("string_list_data"):
                    usernames.add(name)
                    return usernames
        if data.get("string_list_data"):
            return extract_usernames(data["string_list_data"])
        return usernames

    if isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                name = _clean(item)
                if name:
                    usernames.add(name)
            elif isinstance(item, dict):
                string_list = item.get("string_list_data")
                if isinstance(string_list, list) and string_list:
                    for entry in string_list:
                        if isinstance(entry, dict):
                            name = _clean(entry.get("value"))
                            if name:
                                usernames.add(name)
                else:
                    usernames |= extract_usernames(item)
        return usernames

    return usernames


def _load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _find_files(root: Path, patterns: Iterable[str]) -> list[Path]:
    found: list[Path] = []
    for pattern in patterns:
        # Directly in root first, then anywhere below it (official exports
        # nest these under connections/followers_and_following/).
        direct = sorted(root.glob(pattern))
        nested = sorted(p for p in root.rglob(pattern) if p not in direct)
        for path in direct + nested:
            if path not in found:
                found.append(path)
    return found


def parse_export_dir(path: str | Path) -> ExportData:
    """Parse an extracted official export folder.

    Looks for ``followers_1.json`` (and any ``followers*.json`` parts) and
    ``following.json``, either at the top level or nested anywhere below,
    e.g. ``connections/followers_and_following/``.
    """
    root = Path(path).expanduser()
    if not root.is_dir():
        raise FileNotFoundError(f"Export folder not found: {root}")

    follower_files = _find_files(root, ["followers_*.json", "followers.json"])
    following_files = _find_files(root, ["following.json"])

    if not follower_files and not following_files:
        raise FileNotFoundError(
            f"No followers_*.json or following.json found under {root}. "
            "Point this at your extracted Instagram data export "
            "(JSON format), not at a zip file."
        )

    followers: set[str] = set()
    for file in follower_files:
        followers |= extract_usernames(_load_json(file))

    following: set[str] = set()
    for file in following_files:
        following |= extract_usernames(_load_json(file))

    return ExportData(followers=frozenset(followers), following=frozenset(following))


def load_snapshot_or_export(path: str | Path) -> ExportData:
    """Load either a snapshot JSON file or an export folder.

    A snapshot file is the JSON written by the ``snapshot`` subcommand:
    ``{"created_at": ..., "followers": [...], "following": [...]}``.
    A plain followers/following JSON file is also accepted and treated as
    followers-only or following-only based on its filename.
    """
    target = Path(path).expanduser()
    if target.is_dir():
        # A folder may contain a snapshot file instead of a raw export.
        try:
            return parse_export_dir(target)
        except FileNotFoundError:
            snapshots = sorted(target.glob("snapshot-*.json"))
            if snapshots:
                return load_snapshot_or_export(snapshots[-1])
            raise
    if not target.is_file():
        raise FileNotFoundError(f"Not found: {target}")

    data = _load_json(target)
    if isinstance(data, dict) and ("followers" in data or "following" in data):
        return ExportData(
            followers=frozenset(extract_usernames(data.get("followers", []))),
            following=frozenset(extract_usernames(data.get("following", []))),
        )
    usernames = frozenset(extract_usernames(data))
    if "following" in target.name:
        return ExportData(followers=frozenset(), following=usernames)
    return ExportData(followers=usernames, following=frozenset())
