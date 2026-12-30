"""Validate an existing snapshot against the timetable-year rollover."""

import argparse
import json
from datetime import date
from pathlib import Path

from get_snapshot import validate_calendar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot-dir", default="./data/latest")
    parser.add_argument("--as-of", type=date.fromisoformat)
    args = parser.parse_args()

    calendar_path = Path(args.snapshot_dir) / "calendar.json"
    calendar = json.loads(calendar_path.read_text(encoding="utf-8"))
    try:
        validate_calendar(calendar, args.as_of)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Snapshot calendar is valid for {args.as_of or date.today().isoformat()}")


if __name__ == "__main__":
    main()
