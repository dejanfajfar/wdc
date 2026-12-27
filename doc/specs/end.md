# End a task (`wdc end`)

Status: Implemented

## Goal
- Record when the current task was finished.

## Non-goals
- Choosing the task by id (use `amend`).

## Acceptance Criteria
- [x] Given the last entry of the month file is an open task, when `wdc end -e 1630` is run, then a new version of it with end `1630` is stored.
- [x] Given no `-e`, when the command is run, then the current time is used.
- [x] Given `-d YYYY-MM-DD`, when the command is run, then the month file of that date is used.
- [ ] Given entries for several days, when the command is run, then the last open task of the requested day is ended.

## Edge Cases
- null/empty: fails with a traceback if there is no file for the month.
- duplicates/idempotency: running it again overwrites the end time with a new version.
- concurrency/race: there is no file locking.
- permissions/visibility: needs read and write access to `~/.wdc`.
- wrong task: the entry written last is changed, even if it is from another day or was just amended.
- invalid date: silently replaced by today.
