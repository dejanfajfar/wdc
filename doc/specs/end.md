# End a task (`wdc end`)

Status: Implemented

## Goal
- Record when the running task was finished.

## Non-goals
- Choosing the task by id (use `amend`).

## Acceptance Criteria
- [x] Given a running task, when `wdc end -e 1630` is run, then a new version of it with end `1630` is stored.
- [x] Given no `-e`, when the command is run, then the current time is used.
- [x] Given `-d YYYY-MM-DD`, when the command is run, then the running task of that date is ended.
- [x] Given several open tasks on the day, when the command is run, then the one with the latest start is ended.
- [x] Given no running task, when the command is run, then a warning is shown and nothing is stored.

## Edge Cases
- null/empty: without a month file the warning is shown.
- duplicates/idempotency: running it again does not change an ended task.
- concurrency/race: there is no file locking.
- permissions/visibility: needs read and write access to `~/.wdc`.
- end before start: accepted.
- invalid date: silently replaced by today.
