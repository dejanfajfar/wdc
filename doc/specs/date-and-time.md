# Date and time input

Status: Implemented

## Goal
- Enter dates and times quickly on the command line.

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
