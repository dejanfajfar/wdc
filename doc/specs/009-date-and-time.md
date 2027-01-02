# 009 — Date and time input

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [001-calc](001-calc.md), [002-start](002-start.md), [003-end](003-end.md), [004-list](004-list.md), [006-amend](006-amend.md), [007-export](007-export.md)

## Executive Summary

Defines the canonical date and time formats accepted across `wdc` so users can enter timestamps quickly and consistently on the command line.

## Application Context

- **Entry point:** Shared validation layer used by CLI commands and interactive slash commands.
- **Storage:** Values are persisted in the same `hhmm` and `YYYY-MM-DD` formats in `~/.wdc/YYYYMM.csv` and `~/.wdc/settings.toml`.
- **Implementation:** `wdc/time.py` (`WdcTime` and validation helpers).

## Functional Requirements

- **FR-1:** Accept times formatted as 24-hour `hhmm` from `0000` to `2359`.
- **FR-2:** Accept dates formatted as `YYYY-MM-DD`.
- **FR-3:** Reject inputs with trailing or extra characters (such as `0800abc`).
- **FR-4:** Reject impossible calendar dates (such as `2020-02-31`) and invalid date strings with an error.

## Non-goals

- Time zones, 12 hour format, locale specific dates.

## Acceptance Criteria

- [x] Given a time, when it is entered as `hhmm` from `0000` to `2359`, then it is accepted.
- [x] Given a date, when it is entered as `YYYY-MM-DD`, then it is accepted.
- [ ] Given input with extra characters such as `0800abc`, when it is entered, then it is rejected.
- [ ] Given an impossible date such as `2020-02-31`, when it is entered, then it is rejected.
- [ ] Given an invalid date, when it is entered, then an error is shown.

## Edge Cases

- null/empty: an omitted date means today.
- duplicates/idempotency: not applicable.
- concurrency/race: not applicable.
- permissions/visibility: not applicable.
- invalid date: silently replaced by today.
