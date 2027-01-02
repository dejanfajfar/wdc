# 005 — Task details (`wdc info`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [006-amend](006-amend.md), [008-storage](008-storage.md), [010-interactive-mode](010-interactive-mode.md), [015-info-task-picker](015-info-task-picker.md)

## Executive Summary

Shows everything stored about a single task, including its full untruncated message and its revision history across all month files.

## Application Context

- **Entry point:** CLI command `wdc info ID` and interactive command `/info` (which opens a task picker when no id is given).
- **Storage:** Read-only scan across all `~/.wdc/YYYYMM.csv` files.
- **Implementation:** `wdc/runner.py`, `wdc/controller/work_day.py`, `wdc/helper/io.py`.

## Functional Requirements

- **FR-1:** Search all month files for the given task id and display its latest version with the full message.
- **FR-2:** List any earlier versions of the task newest first, or show `No history found` when only one version exists.
- **FR-3:** Display a "not found" message when no task matches the given id.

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
