# 007 — Export tasks (`wdc export`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [008-storage](008-storage.md), [009-date-and-time](009-date-and-time.md)

## Executive Summary

Exports logged tasks to JSON or CSV files so they can be used in other time tracking tools. Optionally prints the exported payload to standard output as well.

## Application Context

- **Entry point:** CLI command `wdc export` and interactive command `/export`.
- **Storage:** Reads `~/.wdc/YYYYMM.csv` and writes to the target output file (default: `./export_YYYYMM.JSON` or `./export_YYYYMM.CSV`).
- **Implementation:** `wdc/runner.py`, `wdc/controller/export_import.py`.

## Functional Requirements

- **FR-1:** Export the target date's tasks (default: today, override with `-d`) as JSON by default, or CSV with `--csv`.
- **FR-2:** Write output to `-o` when provided, otherwise to `./export_YYYYMM.JSON` (or `./export_YYYYMM.CSV`).
- **FR-3:** When `--pipe` is passed, also print the exported content to stdout.
- **FR-4:** Export only the latest version of each task by default, or all versions when `-r` is passed.

## Non-goals

- Importing tasks.
- Exporting more than one day.

## Acceptance Criteria

- [x] Given no options, when `wdc export` is run, then today's tasks are written as JSON to `./export_YYYYMM.JSON`.
- [x] Given `--csv`, when the command is run, then CSV is written to `./export_YYYYMM.CSV`.
- [x] Given `-d` and `-o`, when the command is run, then the tasks of that date are written to that file.
- [x] Given `--pipe`, when the command is run, then the content is also printed.
- [x] Given `-r`, when the command is run, then all versions of the tasks are exported.

## Edge Cases

- null/empty: a day without tasks gives `[]` (JSON) or an empty file (CSV).
- duplicates/idempotency: an existing file is overwritten without warning, including the export of another day of the same month.
- concurrency/race: there is no file locking.
- permissions/visibility: needs write access to the target folder.
- JSON fields: the date is missing and the message is called `message`.
- CSV: no header and no escaping.

## Open Questions

- Should an export cover a day or a month?
