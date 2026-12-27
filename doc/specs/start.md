# Start a task (`wdc start`)

Status: Implemented

## Goal
- Log the start of a work task with as little typing as possible.

## Non-goals
- Ending or changing earlier tasks.
- Detecting overlapping tasks.

## Acceptance Criteria
- [x] Given a valid time, when `wdc start 0900` is run, then a task with a new id and today's date is stored.
- [x] Given `-d YYYY-MM-DD`, when the command is run, then the task is stored for that date.
- [x] Given `-e hhmm`, when the command is run, then the task is stored with that end time.
- [x] Given `-m` and one or more `-t`, when the command is run, then the message and the alphabetically sorted tags are stored.
- [x] Given an invalid start time, when the command is run, then an error is shown and nothing is stored.

## Edge Cases
- null/empty: the start time is mandatory; end, message and tags may be empty.
- duplicates/idempotency: running the same command twice creates two tasks.
- concurrency/race: there is no file locking.
- permissions/visibility: `~/.wdc` is created if missing.
- invalid date: silently replaced by today.
- previous task: stays open.
- end before start: accepted.
- special characters: `;`, `|`, quotes and line breaks can corrupt the stored data.

## Open Questions
- Should starting a task end the previous one? `feature/stats` does this.
