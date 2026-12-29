"""Download and validate the Open Night Train Database snapshot."""

import argparse
import json
from datetime import date, datetime, timezone
from pathlib import Path

import requests


TABLES = [
    "agencies",
    "stops",
    "routes",
    "trips",
    "trip_stop",
    "calendar",
    "calendar_dates",
    "translations",
    "classes",
    "view_ontd_map",
    "view_ontd_list",
    "view_ontd_details",
    "view_ontd_cities",
]
API_URL = (
    "https://script.google.com/macros/s/"
    "AKfycbwY9zNQFq0urCHsTstWRKxLe0SstWrwyY04tSuDIVb_yRCtTs_HDlRARS-5fqltgEZr/exec"
)


def parse_calendar_date(value):
    """Return a calendar date from the formats emitted by the Apps Script."""
    if isinstance(value, int):
        return datetime.strptime(str(value), "%Y%m%d").date()
    if isinstance(value, str) and value:
        if len(value) == 8 and value.isdigit():
            return datetime.strptime(value, "%Y%m%d").date()
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    return None


def validate_calendar(calendar, as_of=None):
    """Reject a snapshot that has no service period beyond the timetable change."""
    if as_of is None:
        as_of = datetime.now(timezone.utc).date()
    if as_of < date(as_of.year, 12, 14):
        return

    next_year = as_of.year + 1
    end_dates = [
        parsed
        for row in calendar.values()
        if isinstance(row, dict)
        for parsed in [parse_calendar_date(row.get("end_date"))]
        if parsed is not None
    ]
    latest_end = max(end_dates, default=None)
    if latest_end is None or latest_end < date(next_year, 1, 1):
        latest = latest_end.isoformat() if latest_end else "none"
        raise ValueError(
            "calendar.json has no service period covering the next timetable year "
            f"({next_year}); latest end_date is {latest}"
        )


def fetch_snapshot(session=None):
    """Fetch all tables and validate them before any local file is replaced."""
    session = session or requests.Session()
    snapshots = {}
    for table in TABLES:
        response = session.get(
            API_URL,
            params={"table": table},
            timeout=60,
            headers={"User-Agent": "night-train-data-snapshot/1.0"},
        )
        response.raise_for_status()
        try:
            payload = response.json()
        except ValueError as exc:
            raise ValueError(f"{table} response is not valid JSON") from exc
        if not isinstance(payload, dict):
            raise ValueError(f"{table} response is not a JSON object")
        snapshots[table] = payload

    validate_calendar(snapshots["calendar"])
    return snapshots


def write_snapshot(snapshots, output_dir):
    """Replace snapshot files only after the complete download has passed validation."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for table, payload in snapshots.items():
        target = output_dir / f"{table}.json"
        temporary = target.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        temporary.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        default="./data/latest",
        help="directory where the validated snapshot is written",
    )
    args = parser.parse_args()
    write_snapshot(fetch_snapshot(), args.output_dir)


if __name__ == "__main__":
    main()
