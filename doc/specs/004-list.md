# 004 — List tasks (`wdc list`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [008-storage](008-storage.md), [009-date-and-time](009-date-and-time.md), [014-list-rounded-table](014-list-rounded-table.md)

## Executive Summary

Provides a tabular overview of the tasks logged on a single day. By default it shows only the latest version of each task, with an option to inspect all historical versions.

## Application Context

- **Entry point:** CLI command `wdc list` and interactive command `/list`.
- **Storage:** Read-only access to `~/.wdc/YYYYMM.csv`.
- **Implementation:** `wdc/runner.py`, `wdc/controller/work_day.py`, `wdc/helper/io.py`.

## Functional Requirements

- **FR-1:** Display tasks for the target date (default: today, override with `-d YYYY-MM-DD`) in a table with id, date, start, end, tags, and message.
- **FR-2:** Show only the latest version of each task by default.
- **FR-3:** When `-a` is passed, show all versions of the day's tasks in the order they were written.
- **FR-4:** Show `No tasks found` when there are no tasks for the target date.
- **FR-5:** Order tasks by start time.

## Non-goals

- Listing more than one day.
- Totals or statistics.

## Acceptance Criteria

- [x] Given tasks for today, when `wdc list` is run, then a table with id, date, start, end, tags and message is shown.
- [x] Given `-d YYYY-MM-DD`, when the command is run, then the tasks of that date are shown.
- [x] Given an amended task, when the command is run, then only its latest version is shown.
- [x] Given `-a`, when the command is run, then all versions are shown in the order they were written.
- [x] Given no tasks, when the command is run, then "No tasks found" is shown.
- [ ] Given several tasks, when the command is run, then they are ordered by start time.

## Edge Cases

- null/empty: see "No tasks found" above.
- duplicates/idempotency: read only.
- concurrency/race: not applicable.
- permissions/visibility: needs read access to `~/.wdc`.
- long messages: cut to 10 characters; `..` is added to every non-empty message.
- ordering: hours and minutes are added up for sorting, so the order can be wrong.
- moved task: after moving a task to another month with `amend`, the old version is still listed on the old date.
