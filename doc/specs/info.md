# Task details (`wdc info`)

Status: Implemented

## Goal
- Show everything known about one task, including its earlier versions.

## Non-goals
- Changing the task.

## Acceptance Criteria
- [x] Given an existing id, when `wdc info ID` is run, then the latest version is shown with the full message.
- [x] Given a task with several versions, when the command is run, then the earlier versions are listed, newest first.
- [x] Given a task with one version, when the command is run, then "No history found" is shown.
- [x] Given an unknown id, when the command is run, then a "not found" message is shown.

## Edge Cases
- null/empty: fails with a traceback if `~/.wdc` does not exist.
- duplicates/idempotency: read only; all month files are searched for the id.
- concurrency/race: not applicable.
- permissions/visibility: needs read access to `~/.wdc`.
