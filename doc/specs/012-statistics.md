# 012 — Weekly and monthly statistics (`wdc statw`, `wdc statm`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** issue #15, [008-storage](008-storage.md), [010-interactive-mode](010-interactive-mode.md), [013-task-duration](013-task-duration.md)

## Executive Summary

Summarizes how much time was worked per day and per tag over an ISO week or a calendar month, giving users an overview beyond the single-day `list` command.

## Application Context

- **Entry point:** CLI commands `wdc statw [YYYY-Www]` and `wdc statm [YYYYMM]`, and interactive slash commands `/statw` and `/statm`.
- **Storage:** Read-only access to `~/.wdc/YYYYMM.csv` (potentially two files when an ISO week spans a month boundary).
- **Implementation:** `wdc/runner.py`, `wdc/controller/work_day.py`, `wdc/interactive.py`.

## Functional Requirements

- **FR-1:** `wdc statw [YYYY-Www]` displays start, end, duration per day, and total work time for the specified ISO week (default: current week).
- **FR-2:** `wdc statm [YYYYMM]` displays the same summary for the specified month (default: current month).
- **FR-3:** When tasks have tags, show time per tag per day in alphabetical order (excluding `break` entries from work time).
- **FR-4:** Sum the individual task durations per day (not first start to last end) so gaps are excluded.
- **FR-5:** When an ISO week spans two months, include tasks from both month files.
- **FR-6:** In interactive mode, use the working date set by `/date` unless an explicit period argument is supplied.
- **FR-7:** Reject invalid months and ISO weeks (including week 53 in years with only 52 weeks) with an error.

## Non-goals

- Charts, or exporting the statistics.

## Acceptance Criteria

- [x] Given tasks in an ISO week, when `wdc statw YYYY-Www` is run, then start, end and duration per day are shown.
- [x] Given tasks in a month, when `wdc statm YYYYMM` is run, then the same is shown for the month.
- [x] Given no argument, when either command is run, then the current week or month is used.
- [x] Given tagged tasks, when either command is run, then the time per tag per day is shown.
- [x] Given a period, when either command is run, then the total work time is shown.
- [x] Given a week spanning two months, when `statw` is run, then tasks of both months are included.
- [x] Given tasks with gaps, the daily duration sums their durations, not the time between the first start and last end.
- [x] Given a working date selected with `/date`, `/statw` and `/statm` use that date unless a period is supplied.

## Edge Cases

- null/empty: a period without tasks shows a warning; untagged tasks create no unnamed column.
- duplicates/idempotency: read only; only the latest version of a task counts, even after moving to another month.
- concurrency/race: not applicable.
- permissions/visibility: needs read access to `~/.wdc`.
- open tasks: count as `00:00`; leave the end blank if no task ended that day.
- breaks: exclude tasks tagged `break` from work time, as in the interactive status line.
- several tags: the full duration counts once for each distinct tag. Show non-empty tags in alphabetical order.
- invalid input: reject invalid months and ISO weeks, including week 53 in years with only 52 weeks.
