"""Privacy-first Instagram unfollower checker.

Works only from Instagram's official "Download your information" export.
No scraping, no login automation, no API abuse.
"""

from .core import Diff, Report, build_report, diff_exports, save_snapshot
from .parser import ExportData, extract_usernames, load_snapshot_or_export, parse_export_dir

__version__ = "1.0.0"
__all__ = [
    "Diff",
    "ExportData",
    "Report",
    "build_report",
    "diff_exports",
    "extract_usernames",
    "load_snapshot_or_export",
    "parse_export_dir",
    "save_snapshot",
]
