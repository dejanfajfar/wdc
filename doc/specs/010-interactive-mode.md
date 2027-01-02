# 010 — Interactive mode

- **Status:** Implemented
- **Availability:** Interactive
- **Related:** [002-start](002-start.md), [003-end](003-end.md), [005-info](005-info.md), [006-amend](006-amend.md), [011-settings](011-settings.md)

## Executive Summary

Provides a full-screen interactive session (started by running `wdc` with no subcommand) so users can log and review work continuously without retyping `wdc` for every command.

## Application Context

- **Entry point:** Running `wdc` without a subcommand in an interactive terminal.
- **Storage:** Reads/writes task data in `~/.wdc/YYYYMM.csv`, settings in `~/.wdc/settings.toml`, and command history in `~/.wdc/history`.
- **Implementation:** `wdc/interactive.py`, `wdc/tui.py`, `wdc/themes.py`, `wdc/settings_dialog.py` (built with `prompt_toolkit`, a runtime dependency).

## Functional Requirements

- **FR-1:** Render a full-screen view with a header (logo and real version), two columns, and a footer status line; hide the right column when the terminal is narrower than 100 columns.
- **FR-2:** In the left column, show the command input at the top and scrollable output below (PageUp/PageDown); keep the header, right column, and footer fixed while scrolling.
- **FR-3:** In the right column, show today's date, a workday progress bar (booked work time vs. `work_time`, breaks excluded), and today's tasks (`Start`, `Tags`, `Message`; break entries show `BREAK` in `Tags` with no message).
- **FR-4:** Support slash commands mirroring the CLI (`/calc`, `/start`, `/end`, `/list`, `/info`, `/amend`, `/export`, `/settings`) plus session commands (`/date`, `/break`, `/help`, `/exit`), keeping the session running after command errors.
- **FR-5:** Provide tab completion (commands, options, tags, task ids) and persistent input history recalled with arrow up (`~/.wdc/history`).
- **FR-6:** `/date YYYY-MM-DD` sets the session's working date (shown in the prompt and used as default for `/start`, `/end`, `/list`, `/export`, and the task picker); `/date` returns to today, and `-d` still overrides it.
- **FR-7:** `/start` without a start time (including when only options like `-t` or `-m` are given) and `/end` without `-e` use the current time.
- **FR-8:** `/break [hhmm]` ends the active task and starts a break entry (tagged `break`), switching to `[Break]` mode and showing a large countdown from `break_duration` (`-MM:SS` once overdue); `/start` ends the break and switches to `[Working]`, `/end` ends the break and switches to `[Idle]`, and both dismiss the countdown.
- **FR-9:** Display a footer status line with the current mode (`[Working]`, `[Break]`, or `[Idle]`), the running task's elapsed time (`00:MM:SS` refreshed every second for the first 15 minutes, then `HH:MM`, plus tags and message), and remaining work time for today (`Remaining HH:MM`, `Done`, or `Overtime HH:MM`) excluding breaks.
- **FR-10:** `/info` and `/amend` without an id open a task picker overlay for the working date; for `/amend` without options, insert the chosen id into the prompt.
- **FR-11:** Support live theme switching via the `theme` [setting](011-settings.md) (`default`, `light`, `mono`), and open the settings dialog on top of the view.
- **FR-12:** Apply the shared task rules also outside the session: `start` ends the running task of the same day unless it started later; `end` ends the open task with the latest start.

## Non-goals

- Natural language input or any AI model.
- Mouse control outside the dialogs.
- Choosing what the columns show.
- Changing the data format.

## Acceptance Criteria

- [x] Given a terminal, when the session starts, then header, both columns and footer fill the screen.
- [x] Given long output, when it is scrolled, then the header, right column and footer stay in place.
- [x] Given a task is written, when the view is updated, then the right column shows it.
- [x] Given a narrow terminal, when the session is shown, then only the left column is visible.
- [x] Given a source checkout or an installation, when the header or `wdc --version` is shown, then it has the real version.
- [x] Given a terminal, when `wdc` is run, then a prompt and the status line are shown.
- [x] Given a session, when any existing command is entered with `/`, then it has the same effect and output as on the command line.
- [x] Given a command fails, when the error is shown, then the session continues.
- [x] Given `/exit` or Ctrl+D, when it is entered, then the session ends.
- [x] Given a partly typed input, when completion is used, then matching commands, options, tags and task ids are offered.
- [x] Given earlier input, including from previous sessions, when arrow up is pressed, then it is recalled.
- [x] Given a running task, when the prompt is shown, then the status line shows `[Working]`, its elapsed time, tags and message.
- [x] Given no running task, when the prompt is shown, then the status line shows `[Idle]`.
- [x] Given a running task, when `/break` is entered, then the task ends, a break starts and the mode switches to `[Break]`.
- [x] Given `[Break]` mode, when `/start` is entered, then the break ends and the mode switches to `[Working]`.
- [x] Given `[Break]` mode, when `/end` is entered, then the break ends and the mode switches to `[Idle]`.
- [x] Given a break entry today, when remaining work time is calculated, then the break duration is not counted as worked time.
- [x] Given `[Break]` mode, when the view is rendered, then a large countdown from `break_duration` is shown; when `/start` or `/end` runs, it disappears.
- [x] Given a running task started less than 15 minutes ago, when the status line is shown, then elapsed time is displayed as `00:MM:SS` and refreshes every second.
- [x] Given a running task started 15 or more minutes ago, when the status line is shown, then elapsed time is displayed as `HH:MM`.
- [x] Given tasks today, when the prompt is shown, then the status line shows the remaining work time based on booked tasks (`Remaining HH:MM`, `Done`, or `Overtime HH:MM`).
- [x] Given `/info` or `/amend` without an id, when it is entered, then a task can be chosen from a menu.
- [x] Given `/date YYYY-MM-DD`, when a command without `-d` is entered, then it applies to that date.
- [x] Given a session, when `/start` is entered without a start time (with or without options), then the current time is used.
- [x] Given a session, when `/end` is entered without `-e`, then the current time is used.
- [x] Given a running task, when a later task is started, then the running task ends at the new start time.
- [x] Given a running task, when `end` is run, then that task is ended, regardless of what was written last.
- [x] Given no running task, when `end` is run, then a warning is shown and nothing is stored.
- [x] Given a task is written during a session, when it is stored, then it has the time of writing as timestamp.

## Edge Cases

- null/empty: empty input does nothing; without tasks the status line says so and the picker shows "No tasks found".
- duplicates/idempotency: same as the command line.
- concurrency/race: the files can be changed by another terminal, so they are read again for every command and status update.
- permissions/visibility: a missing `~/.wdc` must not end the session; the input history is stored in `~/.wdc/history`.
- no interactive terminal: `wdc` shows the help, as today.
- Ctrl+C: discards the current input.
- midnight: the status line and the default date follow the current day.
