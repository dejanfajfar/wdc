# Calculate workday end (`wdc calc`)

Status: Implemented

## Goal
- Answer the question "how long do I have to work today?" from the start time of the workday.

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
- permissions/visibility: reads `~/.wdc/settings.toml` if it exists, see [settings](settings.md).
- midnight: a result past midnight wraps around (`2000` gives `0415`) without a hint that it is the next day.
