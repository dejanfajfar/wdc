# Settings (`wdc settings`, `/settings`)

Status: Implemented

## Goal
- View and change the settings of the application, starting with the values which determine the workday end.

## Non-goals
- A dialog outside interactive mode.
- Changing the storage location.
- Different values per day.

## Behaviour
- `/settings` without arguments opens a dialog with a field per setting (a radio list for settings with fixed choices such as `theme`). Enter or Save stores the changes, Esc or Cancel discards them, an empty text field restores the default.
- `wdc settings` lists every setting with its value and description.
- `wdc settings set NAME VALUE` changes a setting, `wdc settings reset NAME` restores the default.
- Settings: `work_time` (`hhmm`, default `0745`), `break_duration` (minutes, default `30`) and `theme` (`default`, `light`, `mono`, default `default`).
- They are stored in `~/.wdc/settings.toml` and used by `calc`, the status line and the interactive mode theme.

## Acceptance Criteria
- [x] Given no settings file, when `wdc settings` is run, then the defaults are listed.
- [x] Given `wdc settings set work_time 0800`, when the settings are listed, then `0800` is shown.
- [x] Given changed settings, when `wdc calc` is run without `-b` and `-d`, then they are used.
- [x] Given `-b` or `-d`, when `wdc calc` is run, then the option wins over the setting.
- [x] Given changed settings, when the status line is shown, then the remaining work time uses `work_time`.
- [x] Given a changed `theme` setting, when interactive mode renders, then the selected theme applies immediately.
- [x] Given a changed setting, when it is reset, then the default applies again.
- [x] Given an unknown name or an invalid value, when it is set, then an error is shown and nothing is stored.
- [x] Given a session, when `/settings set` or `/settings reset` is entered, then it behaves like on the command line, with completion of actions and names.
- [x] Given a session, when `/settings` is entered, then the dialog shows the current values.
- [x] Given changed fields, when they are saved, then they are stored; an empty field restores the default.
- [x] Given an invalid value, when it is saved, then the dialog stays open with an error and nothing is stored.
- [x] Given the dialog, when it is cancelled, then nothing is stored.

## Edge Cases
- null/empty: without a file the defaults apply.
- duplicates/idempotency: setting the same value again changes nothing.
- concurrency/race: there is no file locking, the last write wins.
- permissions/visibility: `~/.wdc` is created if missing.
- damaged file or invalid stored value: an error names the problem.
