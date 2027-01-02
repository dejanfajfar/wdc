# 011 — Settings (`wdc settings`, `/settings`)

- **Status:** Implemented
- **Availability:** CLI, Interactive
- **Related:** [001-calc](001-calc.md), [010-interactive-mode](010-interactive-mode.md)

## Executive Summary

Lets users view, update, and reset application settings such as workday length, default break duration, and interactive mode theme. Settings persist in a TOML file and apply immediately across CLI and interactive mode.

## Application Context

- **Entry point:** CLI command `wdc settings` (`set`, `reset`) and interactive command `/settings` (dialog overlay when run without arguments).
- **Storage:** `~/.wdc/settings.toml` (defaults apply when the file does not exist).
- **Implementation:** `wdc/controller/settings.py`, `wdc/settings_dialog.py`, `wdc/runner.py`, `wdc/interactive.py`.

## Functional Requirements

- **FR-1:** Manage the following settings:
  - `work_time` (`hhmm`, default `0745`)
  - `break_duration` (minutes, default `30`)
  - `theme` (`default`, `light`, `mono`, default `default`)
- **FR-2:** List all settings with their current values and descriptions when `wdc settings` is run.
- **FR-3:** Support `wdc settings set NAME VALUE` and `wdc settings reset NAME`, rejecting unknown names or invalid values with an error without writing to disk.
- **FR-4:** In interactive mode, support `/settings set` and `/settings reset` with completion of actions and setting names.
- **FR-5:** In interactive mode, `/settings` without arguments opens a dialog showing current values (with a radio list for fixed-choice settings such as `theme`); Enter/Save persists changes (empty text field restores default), Esc/Cancel discards them, and invalid values keep the dialog open with an error.
- **FR-6:** Apply settings in `calc` (CLI flags `-b`/`-d` override), the interactive status line (`work_time`), break countdown (`break_duration`), and interactive rendering (`theme` updates immediately).

## Non-goals

- A dialog outside interactive mode.
- Changing the storage location.
- Different values per day.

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
