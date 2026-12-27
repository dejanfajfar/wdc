# List tasks (`wdc list`)

Status: Implemented

## Goal
- Give an overview of the tasks of one day.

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
