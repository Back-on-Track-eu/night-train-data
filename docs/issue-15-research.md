# Issue 15 research record

Issue [#15](https://github.com/Back-on-Track-eu/night-train-data/issues/15) reports 2027 timetable differences for trips whose current service period ends on 13 December 2026.

## Reproduction

The repository snapshot at commit `1c4dce6` has no service period after 13 December 2026.

```text
python scripts/validate_snapshot.py --as-of 2026-12-13
Snapshot calendar is valid for 2026-12-13

python scripts/validate_snapshot.py --as-of 2026-12-29
error: calendar.json has no service period covering the next timetable year (2027); latest end_date is 2026-12-13
```

The Apps Script address documented in `README.md` returns the same calendar data at the time of this check. Its response has HTTP status 200, valid JSON, and a latest `end_date` of `2026-12-13`. The endpoint returned intermittent HTTP 404 responses during repeated checks, so the downloader now fails clearly on an unsuccessful response instead of writing an HTML error page as JSON.

## Source checks

Transitous documents that its processed GTFS data comes from public sources and provides both the source catalogue and a production MOTIS API.

- [Transitous API and usage policy](https://transitous.org/api/)
- [Transitous source catalogue](https://transitous.org/sources/)
- [2027 Austrian railway reference feed listed by Transitous](https://api.transitous.org/gtfs/at_Railway-Current-Reference-Data-2027.gtfs.zip)
- [SNCF source resource listed by Transitous](https://transport.data.gouv.fr/resources/83620/download)
- [Trenitalia source resource listed by Transitous](https://www.data.gouv.fr/api/1/datasets/r/bdecea2c-ebc9-4f22-812d-927e4a2e4bad)

These sources establish that 2027 timetable data is available through the cross-check service. They do not provide an operator-confirmed correction for every one of the 53 rows in Issue #15. The issue itself says that 187 trips were not found and asks maintainers to double-check before changing data. No `data/` rows were changed in this pull request.

## Change in this pull request

`scripts/get_snapshot.py` now validates every HTTP response, parses every table before writing, and rejects a snapshot after 14 December when `calendar.json` has no service period reaching the next year. Writes use temporary files so a failed validation cannot leave a partially refreshed snapshot.

`scripts/validate_snapshot.py` exposes the same check for an existing checkout. The `--as-of` option makes the rollover check reproducible without depending on the machine clock. Unit tests cover the pre-rollover, failed rollover, and passing next-year cases.

The shared Google Sheet still needs to be updated by the database maintainers before the scheduled action can publish 2027 data. This PR leaves that source-of-truth edit to the maintainers because the issue does not contain sufficient operator evidence for a safe bulk data rewrite.
