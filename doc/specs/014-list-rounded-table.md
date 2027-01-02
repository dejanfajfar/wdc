# 014 — Rounded table for `list`

- **Status:** Draft
- **Availability:** CLI, Interactive
- **Related:** `doc/TODO.md`, [004-list](004-list.md)

## Executive Summary

Updates the visual formatting of the `wdc list` table output to use rounded corners for cleaner terminal readability.

## Application Context

- **Entry point:** CLI command `wdc list` and interactive command `/list`.
- **Storage:** None (presentation change only).
- **Implementation:** `wdc/runner.py` (table rendering).

## Functional Requirements

- **FR-1:** Render the `wdc list` table using a rounded border style without altering its columns or data.

## Non-goals

- Changing the columns.

## Acceptance Criteria

- [ ] Given tasks, when `wdc list` is run, then the table has rounded corners.

## Edge Cases

- null/empty: the "No tasks found" message is unchanged.
- duplicates/idempotency: not applicable.
- concurrency/race: not applicable.
- permissions/visibility: not applicable.
