# Weekly and monthly statistics (`wdc statw`, `wdc statm`)

Status: Implemented

## Goal
- Show how much time was worked per day and per tag in a week or month.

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
