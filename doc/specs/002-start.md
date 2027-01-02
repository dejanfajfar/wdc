# 002 — Start a task (`wdc start`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [003-end](003-end.md), [008-storage](008-storage.md), [009-date-and-time](009-date-and-time.md), [010-interactive-mode](010-interactive-mode.md)

## Executive Summary

Logs the start of a work task with as little typing as possible. When a task is already running on the same day, it is automatically ended at the new task's start time.

## Application Context

- **Entry point:** CLI command `wdc start <start>` and interactive command `/start` (which may omit the start time to use the current time).
- **Storage:** Appends to `~/.wdc/YYYYMM.csv`, creating `~/.wdc` if missing.
- **Implementation:** `wdc/runner.py`, `wdc/controller/work_day.py`, `wdc/helper/io.py`.

## Functional Requirements

- **FR-1:** Create and append a new task with a generated id, date (default: today), mandatory start time (`hhmm`), optional end time (`-e`), optional message (`-m`), and optional tags (`-t`, sorted alphabetically).
- **FR-2:** Allow specifying the date with `-d YYYY-MM-DD`.
- **FR-3:** When a task is already running on the same day and did not start later than the new task, end that running task at the new task's start time.
- **FR-4:** Reject an invalid start time with an error without writing anything to storage.

## Non-goals

- Changing earlier tasks, apart from ending the running one.
- Detecting overlapping tasks.

## Acceptance Criteria

- [x] Given a valid time, when `wdc start 0900` is run, then a task with a new id and today's date is stored.
- [x] Given `-d YYYY-MM-DD`, when the command is run, then the task is stored for that date.
- [x] Given `-e hhmm`, when the command is run, then the task is stored with that end time.
- [x] Given `-m` and one or more `-t`, when the command is run, then the message and the alphabetically sorted tags are stored.
- [x] Given a running task on that day which did not start later, when a task is started, then the running task ends at the new start time.
- [x] Given an invalid start time, when the command is run, then an error is shown and nothing is stored.

## Edge Cases

- null/empty: the start time is mandatory; end, message and tags may be empty.
- duplicates/idempotency: running the same command twice creates two tasks.
- concurrency/race: there is no file locking.
- permissions/visibility: `~/.wdc` is created if missing.
- invalid date: silently replaced by today.
- earlier start: a task starting before the running one leaves it open.
- end before start: accepted.
- special characters: `;`, `|`, quotes and line breaks can corrupt the stored data.
