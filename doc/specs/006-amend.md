# 006 — Change a task (`wdc amend`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [005-info](005-info.md), [008-storage](008-storage.md), [009-date-and-time](009-date-and-time.md), [010-interactive-mode](010-interactive-mode.md)

## Executive Summary

Allows correcting an existing task (start, end, date, message, or tags) without overwriting history. Every amendment appends a new timestamped version to storage.

## Application Context

- **Entry point:** CLI command `wdc amend ID` and interactive command `/amend` (which opens a task picker when no id is given).
- **Storage:** Searches `~/.wdc/YYYYMM.csv` files and appends the updated task version to the month file corresponding to the task's date.
- **Implementation:** `wdc/runner.py`, `wdc/controller/work_day.py`, `wdc/helper/io.py`.

## Functional Requirements

- **FR-1:** Look up the existing task by `ID` and return an error if it does not exist.
- **FR-2:** Append a new version of the task applying any provided `-s` (start), `-e` (end), `-m` (message), or `-d` (date) options while keeping omitted fields unchanged.
- **FR-3:** When `-t` is provided, replace the existing tags with the given tags.
- **FR-4:** When a task is moved to another date, hide it from the old date's listing.

## Non-goals

- Deleting tasks.
- Removing a message, tags or end time.

## Acceptance Criteria

- [x] Given an existing id, when `wdc amend ID` is run with `-s`, `-e`, `-m` or `-d`, then a new version with those values is stored.
- [x] Given an option is left out, when the command is run, then that value is kept.
- [x] Given `-t`, when the command is run, then the given tags replace the existing ones.
- [x] Given an unknown id, when the command is run, then an error is shown.
- [ ] Given a task was moved to another date, when the old date is listed, then the task is not shown. (Works within the same month only.)

## Edge Cases

- null/empty: without options an identical version with a new timestamp is stored. Fails with a traceback if `~/.wdc` does not exist.
- duplicates/idempotency: every run adds a version.
- concurrency/race: there is no file locking.
- permissions/visibility: needs read and write access to `~/.wdc`.
- invalid date: replaced by today, which moves the task.
- dates before 2000: rejected, because the date is validated as a time.
