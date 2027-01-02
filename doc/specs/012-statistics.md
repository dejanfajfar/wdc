# 012 — Weekly and monthly statistics (`wdc statw`, `wdc statm`)

- **Status:** Draft (a partial implementation exists on `feature/stats`, see issue #15)
- **Availability:** CLI, Interactive
- **Related:** issue #15, [008-storage](008-storage.md), [013-task-duration](013-task-duration.md)

## Executive Summary

Summarizes how much time was worked per day and per tag over an ISO week or a calendar month, giving users an overview beyond the single-day `list` command.

## Application Context

- **Entry point:** Planned CLI commands `wdc statw [YYYY-Www]` and `wdc statm [YYYYMM]` (and corresponding interactive slash commands).
- **Storage:** Read-only access to `~/.wdc/YYYYMM.csv` (potentially two files when an ISO week spans a month boundary).
- **Implementation:** Not yet implemented on `master`.

## Functional Requirements

- **FR-1:** `wdc statw [YYYY-Www]` displays start, end, duration per day, and total work time for the specified ISO week (default: current week).
- **FR-2:** `wdc statm [YYYYMM]` displays the same summary for the specified month (default: current month).
- **FR-3:** When tasks have tags, show time per tag per day.
- **FR-4:** When an ISO week spans two months, include tasks from both month files.
- **FR-5:** Reject invalid week or month arguments with an error.

## Non-goals

- Charts, or exporting the statistics.

## Acceptance Criteria

- [ ] Given tasks in an ISO week, when `wdc statw YYYY-Www` is run, then start, end and duration per day are shown.
- [ ] Given tasks in a month, when `wdc statm YYYYMM` is run, then the same is shown for the month.
- [ ] Given no argument, when either command is run, then the current week or month is used.
- [ ] Given tagged tasks, when either command is run, then the time per tag per day is shown.
- [ ] Given a period, when either command is run, then the total work time is shown.
- [ ] Given a week spanning two months, when `statw` is run, then tasks of both months are included.

## Edge Cases

- null/empty: a period without tasks shows a warning; untagged tasks create no unnamed column.
- duplicates/idempotency: read only; only the latest version of a task counts.
- concurrency/race: not applicable.
- permissions/visibility: needs read access to `~/.wdc`.
- open tasks: count as `00:00`.
- several tags: the full duration counts for each tag.
- invalid input: an invalid week or month is rejected with an error.
