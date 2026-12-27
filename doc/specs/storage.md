# Data storage

Status: Implemented

## Goal
- Keep the logged tasks locally in a simple, readable format with their history.

## Non-goals
- Synchronisation, multiple users, encryption.
- Configurable storage location.

## Acceptance Criteria
- [x] Given a task is written, when the file is inspected, then it is in `~/.wdc/YYYYMM.csv` as `id;date;start;end;tags;message;timestamp`.
- [x] Given a task is changed, when the file is inspected, then a line was added and earlier lines are unchanged.
- [x] Given several lines with the same id, when the task is read, then the newest timestamp wins.
- [ ] Given any message or tag, when it is written and read again, then it is unchanged.

## Edge Cases
- null/empty: the folder is created on the first `start`; empty values are empty fields.
- duplicates/idempotency: ids are not checked for uniqueness.
- concurrency/race: there is no file locking.
- permissions/visibility: plain text with the default permissions of the user.
- special characters: files are written with quote character `|` but read with `"`.
- damaged lines: a line with missing fields stops the command with an error.
