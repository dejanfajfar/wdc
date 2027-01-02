# 013 — Task duration

- **Status:** Draft
- **Availability:** TBD
- **Related:** `doc/TODO.md`, [004-list](004-list.md), [005-info](005-info.md), [012-statistics](012-statistics.md)

## Executive Summary

Displays how long a task took by calculating the duration from its start and end times on demand, without changing the stored CSV format.

## Application Context

- **Entry point:** Display enhancement for task-viewing commands (to be confirmed under Open Questions).
- **Storage:** No storage changes; calculated dynamically from `start` and `end` fields in `~/.wdc/YYYYMM.csv`.
- **Implementation:** Not yet implemented.

## Functional Requirements

- **FR-1:** Calculate the duration of a task from its latest version's start and end times.
- **FR-2:** Display the calculated duration alongside the task in the chosen views.

## Non-goals

- Storing the duration; it can be calculated on demand.

## Acceptance Criteria

- [ ] Given a task with start and end, when it is shown, then its duration is shown.

## Edge Cases

- null/empty: open task.
- duplicates/idempotency: use the latest version of the task.
- concurrency/race: not applicable.
- permissions/visibility: not applicable.
- end before start.

## Open Questions

- Which commands show the duration?
- What is shown for an open task?
