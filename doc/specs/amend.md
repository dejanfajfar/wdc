# Change a task (`wdc amend`)

Status: Implemented

## Goal
- Correct a logged task while keeping its history.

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
