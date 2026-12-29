"""Regression tests for snapshot freshness validation."""

import unittest
from datetime import date

from get_snapshot import validate_calendar


class SnapshotValidationTests(unittest.TestCase):
    def test_snapshot_before_rollover_does_not_require_next_year(self):
        validate_calendar(
            {"old": {"start_date": "2025-12-14", "end_date": "2026-12-13"}},
            date(2026, 12, 13),
        )

    def test_snapshot_after_rollover_requires_next_year(self):
        with self.assertRaisesRegex(ValueError, "2027"):
            validate_calendar(
                {"old": {"start_date": "2025-12-14", "end_date": "2026-12-13"}},
                date(2026, 12, 14),
            )

    def test_snapshot_with_next_year_period_passes(self):
        validate_calendar(
            {
                "old": {"start_date": "2025-12-14", "end_date": "2026-12-13"},
                "new": {"start_date": "2026-12-14", "end_date": "2027-12-12"},
            },
            date(2026, 12, 29),
        )


if __name__ == "__main__":
    unittest.main()
