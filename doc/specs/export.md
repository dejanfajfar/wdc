# Export tasks (`wdc export`)

Status: Implemented

## Goal
- Get logged tasks into a file for use in other time tracking tools.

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
