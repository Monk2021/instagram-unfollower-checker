"""Command-line interface.

Privacy-first by design: this tool reads only the official Instagram
"Download your information" JSON export that you download yourself.
It never logs in, scrapes, or calls any Instagram API.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import Diff, Report, build_report, diff_exports, save_snapshot
from .parser import ExportData, load_snapshot_or_export, parse_export_dir

# Fictional demo data — no real accounts. Mirrors sample_export/.
DEMO_FOLLOWERS = frozenset(
    {
        "alice_wonder",
        "bob_builds",
        "carol_codes",
        "dave_draws",
        "erin_eats",
        "frank_films",
        "grace_gardens",
        "heidi_hikes",
    }
)
DEMO_FOLLOWING = frozenset(
    {
        "bob_builds",
        "carol_codes",
        "erin_eats",
        "frank_films",
        "ivan_invents",
        "judy_jogs",
        "karl_kicks",
    }
)


def _table(title: str, usernames: list[str]) -> str:
    lines = [f"{title} ({len(usernames)})", "-" * max(len(title) + 4, 24)]
    if not usernames:
        lines.append("  (none)")
    else:
        width = max(len(name) for name in usernames)
        for i, name in enumerate(usernames, start=1):
            lines.append(f"  {i:>3}. @{name:<{width}}")
    return "\n".join(lines)


def format_report(report: Report, heading: str = "Instagram export report") -> str:
    summary = (
        f"{heading}\n"
        f"{'=' * len(heading)}\n"
        f"  Followers : {len(report.followers)}\n"
        f"  Following : {len(report.following)}\n"
        f"  Mutuals   : {len(report.mutuals)}\n"
    )
    return "\n\n".join(
        [
            summary.rstrip(),
            _table("Not following you back", report.not_following_back),
            _table("Fans (you don't follow back)", report.fans),
            _table("Mutuals", report.mutuals),
        ]
    ) + "\n"


def format_diff(diff: Diff) -> str:
    heading = "Snapshot comparison"
    summary = (
        f"{heading}\n"
        f"{'=' * len(heading)}\n"
        f"  Followers : {len(diff.old.followers)} -> {len(diff.new.followers)}\n"
        f"  Following : {len(diff.old.following)} -> {len(diff.new.following)}\n"
        f"  Mutuals   : {len(diff.new_report.mutuals)} (in the newer snapshot)\n"
    )
    return "\n\n".join(
        [
            summary.rstrip(),
            _table("Unfollowers (since the older snapshot)", diff.unfollowers),
            _table("New followers", diff.new_followers),
            _table("Not following you back (newer snapshot)", diff.new_report.not_following_back),
            _table("Fans (newer snapshot)", diff.new_report.fans),
        ]
    ) + "\n"


def _emit(text: str, payload: dict, as_json: bool, output: str | None) -> None:
    rendered = json.dumps(payload, indent=2) + "\n" if as_json else text
    sys.stdout.write(rendered)
    if output:
        Path(output).expanduser().write_text(rendered, encoding="utf-8")
        print(f"\nWritten to {output}", file=sys.stderr)


def _add_output_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--output", metavar="FILE", help="also write the output to FILE")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="instagram-unfollower-checker",
        description=(
            "Find unfollowers and accounts not following you back, using only "
            "Instagram's official data export. No login, no scraping, no API."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_snapshot = sub.add_parser(
        "snapshot", help="save a timestamped snapshot from an export folder"
    )
    p_snapshot.add_argument("export_dir", help="extracted Instagram export folder")
    p_snapshot.add_argument(
        "--snapshots-dir",
        default="snapshots",
        help="where to store snapshots (default: snapshots/)",
    )
    _add_output_args(p_snapshot)

    p_compare = sub.add_parser(
        "compare", help="compare two snapshots or export folders (old, then new)"
    )
    p_compare.add_argument("old", help="older snapshot file or export folder")
    p_compare.add_argument("new", help="newer snapshot file or export folder")
    _add_output_args(p_compare)

    p_report = sub.add_parser(
        "report", help="report on a single export folder or snapshot"
    )
    p_report.add_argument("path", help="export folder or snapshot file")
    _add_output_args(p_report)

    p_demo = sub.add_parser("demo", help="run instantly on built-in fictional sample data")
    _add_output_args(p_demo)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "snapshot":
            data = parse_export_dir(args.export_dir)
            path = save_snapshot(data, args.snapshots_dir)
            payload = {
                "snapshot": str(path),
                "followers_count": len(data.followers),
                "following_count": len(data.following),
            }
            text = (
                f"Snapshot saved: {path}\n"
                f"  Followers : {len(data.followers)}\n"
                f"  Following : {len(data.following)}\n"
            )
            _emit(text, payload, args.json, args.output)

        elif args.command == "compare":
            old = load_snapshot_or_export(args.old)
            new = load_snapshot_or_export(args.new)
            diff = diff_exports(old, new)
            _emit(format_diff(diff), diff.to_dict(), args.json, args.output)

        elif args.command == "report":
            data = load_snapshot_or_export(args.path)
            report = build_report(data)
            _emit(format_report(report), report.to_dict(), args.json, args.output)

        elif args.command == "demo":
            data = ExportData(followers=DEMO_FOLLOWERS, following=DEMO_FOLLOWING)
            report = build_report(data)
            heading = "Demo report (fictional sample data)"
            _emit(format_report(report, heading), report.to_dict(), args.json, args.output)

    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"Error: could not parse JSON ({exc}). "
              "Make sure you downloaded your export in JSON format, not HTML.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
