#!/usr/bin/env python3
"""Generate archive-ready export artifacts from the current database state."""
from __future__ import annotations

import argparse
import sys

from core.services.export_service import ExportService
from infra.config import get_settings
from infra.db.session import SessionLocal


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="JobRadar export/archive utility")
    parser.add_argument(
        "--target",
        required=True,
        choices=["decisions", "digest", "feedback", "portfolio_snapshot"],
        help="Export target",
    )
    parser.add_argument(
        "--format",
        default="json",
        choices=["json", "csv", "markdown"],
        dest="export_format",
        help="Output format",
    )
    parser.add_argument("--user-id", default=None, help="User scope id (default from settings)")
    parser.add_argument("--limit", type=int, default=100, help="Max rows for list-like targets")
    parser.add_argument("--output-dir", default=None, help="Archive directory path")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    settings = get_settings()
    user_id = args.user_id or settings.default_user_id
    output_dir = args.output_dir or settings.export_archive_dir

    db = SessionLocal()
    try:
        svc = ExportService(db, user_id=user_id)
        artifact = svc.build_export(
            target=args.target,
            export_format=args.export_format,
            limit=max(1, args.limit),
        )
        output_path = svc.write_artifact(artifact, output_dir=output_dir)
    finally:
        db.close()

    print(output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
