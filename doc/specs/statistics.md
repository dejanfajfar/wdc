# Weekly and monthly statistics (`wdc statw`, `wdc statm`)

Status: Draft. A partial implementation exists on `feature/stats`, see issue #15.

## Goal
- Show how much time was worked per day and per tag in a week or month.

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
