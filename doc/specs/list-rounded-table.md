# Rounded table for `list`

Status: Draft

## Goal
- Use a rounded table style for the output of `wdc list`.

## Non-goals
- Changing the columns.

## Acceptance Criteria
- [ ] Given tasks, when `wdc list` is run, then the table has rounded corners.

## Edge Cases
- null/empty: the "No tasks found" message is unchanged.
- duplicates/idempotency: not applicable.
- concurrency/race: not applicable.
- permissions/visibility: not applicable.
