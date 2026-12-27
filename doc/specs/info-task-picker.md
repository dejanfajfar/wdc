# Task picker for `info`

Status: Draft

## Goal
- Select a task from a menu instead of typing its id.

## Non-goals
- A full terminal user interface.

## Acceptance Criteria
- [ ] Given no id, when `wdc info` is run, then a list of tasks to choose from is shown.
- [ ] Given a task was chosen, when it is confirmed, then its details are shown.
- [ ] Given an id, when `wdc info ID` is run, then it behaves as before.

## Edge Cases
- null/empty: no tasks to choose from.
- duplicates/idempotency: each task appears once.
- concurrency/race: not applicable.
- permissions/visibility: not applicable.
- no interactive terminal.

## Open Questions
- Which tasks are offered: today's, or a chosen date?
