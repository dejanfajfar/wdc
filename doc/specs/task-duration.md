# Task duration

Status: Draft

## Goal
- Show how long a task took.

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
