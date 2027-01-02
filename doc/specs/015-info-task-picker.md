# 015 — Task picker for `info`

- **Status:** Draft
- **Availability:** CLI
- **Related:** `doc/TODO.md`, [005-info](005-info.md), [010-interactive-mode](010-interactive-mode.md)

## Executive Summary

Lets users select a task from a simple menu when running `wdc info` without a task id on the command line, avoiding the need to look up and copy ids manually.

## Application Context

- **Entry point:** CLI command `wdc info` (when invoked without an `ID` argument). Note that interactive mode already provides an overlay task picker for `/info` (see [010-interactive-mode](010-interactive-mode.md)).
- **Storage:** Read-only access to `~/.wdc/YYYYMM.csv`.
- **Implementation:** Not yet implemented for standalone CLI `wdc info`.

## Functional Requirements

- **FR-1:** When `wdc info` is run without an `ID`, present a selectable menu of candidate tasks (each task appearing once).
- **FR-2:** Once a task is chosen and confirmed, display its details just like `wdc info ID`.
- **FR-3:** Preserve existing behaviour when an `ID` argument is provided directly.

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
