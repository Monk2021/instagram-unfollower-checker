"""Core diff/report logic and snapshot storage. Stdlib only, fully offline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from .parser import ExportData


@dataclass(frozen=True)
class Report:
    followers: frozenset[str]
    following: frozenset[str]

    @property
    def not_following_back(self) -> list[str]:
        """People you follow who do not follow you back."""
        return sorted(self.following - self.followers)

    @property
    def fans(self) -> list[str]:
        """People who follow you whom you do not follow back."""
        return sorted(self.followers - self.following)

    @property
    def mutuals(self) -> list[str]:
        return sorted(self.followers & self.following)

    def to_dict(self) -> dict:
        return {
            "followers_count": len(self.followers),
            "following_count": len(self.following),
            "mutuals_count": len(self.mutuals),
            "mutuals": self.mutuals,
            "not_following_back": self.not_following_back,
            "fans": self.fans,
        }


@dataclass(frozen=True)
class Diff:
    old: ExportData
    new: ExportData

    @property
    def unfollowers(self) -> list[str]:
        """Followed you in the old snapshot, not in the new one."""
        return sorted(self.old.followers - self.new.followers)

    @property
    def new_followers(self) -> list[str]:
        return sorted(self.new.followers - self.old.followers)

    @property
    def newly_followed(self) -> list[str]:
        """Accounts you started following since the old snapshot."""
        return sorted(self.new.following - self.old.following)

    @property
    def no_longer_following(self) -> list[str]:
        return sorted(self.old.following - self.new.following)

    @property
    def new_report(self) -> Report:
        return Report(followers=self.new.followers, following=self.new.following)

    def to_dict(self) -> dict:
        report = self.new_report
        return {
            "old_followers_count": len(self.old.followers),
            "new_followers_count": len(self.new.followers),
            "old_following_count": len(self.old.following),
            "new_following_count": len(self.new.following),
            "unfollowers": self.unfollowers,
            "new_followers": self.new_followers,
            "newly_followed_by_you": self.newly_followed,
            "no_longer_followed_by_you": self.no_longer_following,
            "mutuals_count": len(report.mutuals),
            "not_following_back": report.not_following_back,
            "fans": report.fans,
        }


def build_report(data: ExportData) -> Report:
    return Report(followers=data.followers, following=data.following)


def diff_exports(old: ExportData, new: ExportData) -> Diff:
    return Diff(old=old, new=new)


def save_snapshot(data: ExportData, output_dir: str | Path = "snapshots") -> Path:
    """Write a timestamped snapshot JSON file and return its path."""
    directory = Path(output_dir).expanduser()
    directory.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d-%H%M%S")
    path = directory / f"snapshot-{stamp}.json"
    counter = 1
    while path.exists():
        counter += 1
        path = directory / f"snapshot-{stamp}-{counter}.json"
    payload = {
        "created_at": now.isoformat(),
        "source": "instagram-official-data-export",
        "followers": sorted(data.followers),
        "following": sorted(data.following),
        "counts": {
            "followers": len(data.followers),
            "following": len(data.following),
        },
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path
