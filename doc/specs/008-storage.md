# 008 — Data storage

- **Status:** Implemented
- **Availability:** Internal
- **Related:** [002-start](002-start.md), [003-end](003-end.md), [004-list](004-list.md), [005-info](005-info.md), [006-amend](006-amend.md), [007-export](007-export.md)

## Executive Summary

Defines how `wdc` persists logged tasks locally in a simple, human-readable, append-only CSV format that retains full revision history per task.

## Application Context

- **Entry point:** Internal persistence layer used by all task commands and interactive mode.
- **Storage:** `~/.wdc/YYYYMM.csv`, `;`-separated, without a header: `id;date;start;end;tags;message;timestamp`.
- **Implementation:** `wdc/helper/io.py`, `wdc/classes.py`.

## Functional Requirements

- **FR-1:** Store tasks in `~/.wdc/YYYYMM.csv` using the field order `id;date;start;end;tags;message;timestamp` with no header row.
- **FR-2:** Never modify or delete earlier lines; every task creation or update appends a new line.
- **FR-3:** When reading the current state of a task with multiple lines sharing an id, treat the line with the newest timestamp as authoritative.
- **FR-4:** Preserve arbitrary messages and tags faithfully across a write-and-read round trip.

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
