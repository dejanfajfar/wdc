# 001 — Calculate workday end (`wdc calc`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [009-date-and-time](009-date-and-time.md), [011-settings](011-settings.md)

## Executive Summary

Calculates the expected end time of a workday from a given start time, a target work duration, and a break duration. Answers "how long do I have to work today?" without reading or modifying any logged tasks.

## Application Context

- **Entry point:** CLI command `wdc calc <start>` and interactive command `/calc`.
- **Storage:** Read-only access to `~/.wdc/settings.toml` (when present) for default `work_time` and `break_duration`.
- **Implementation:** `wdc/runner.py`, `wdc/calculator.py`, `wdc/controller/settings.py`.

## Functional Requirements

- **FR-1:** Given a mandatory start time (`hhmm`), compute and print the end time by adding the work duration and break duration.
- **FR-2:** Use `work_time` and `break_duration` from [011-settings](011-settings.md) (defaults: `0745` and `30` minutes) when `-d` or `-b` are not provided.
- **FR-3:** Allow overriding the break duration with `-b` (minutes) and the work duration with `-d` (`hhmm`).
- **FR-4:** Reject invalid start or work duration inputs and negative break values with an error.

## Non-goals

- Reading or writing logged tasks.
- More than one break.

## Acceptance Criteria

- [x] Given a start time of `0800`, when `wdc calc 0800` is run, then `1615` is printed (with the default settings of 7:45 work and a 30 minute break).
- [x] Given `-b 0`, when `wdc calc 0800 -b 0` is run, then `1545` is printed.
- [x] Given `-d 0800`, when `wdc calc 0800 -d 0800` is run, then `1630` is printed.
- [x] Given an invalid time such as `800`, when the command is run, then it is rejected with an error.
- [x] Given a negative break, when the command is run, then it is rejected with an error.

## Edge Cases

- null/empty: the start time is mandatory.
- duplicates/idempotency: nothing is stored, repeated runs give the same result.
- concurrency/race: not applicable.
- permissions/visibility: reads `~/.wdc/settings.toml` if it exists, see [011-settings](011-settings.md).
- midnight: a result past midnight wraps around (`2000` gives `0415`) without a hint that it is the next day.
