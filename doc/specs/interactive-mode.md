# Interactive mode

Status: Implemented

## Goal
- Log and review work in a running session, similar to the Gemini or Copilot CLI, without typing `wdc` for every command.

## Non-goals
- Natural language input or any AI model.
- Mouse control outside the dialogs.
- Choosing what the columns show.
- Changing the data format.

## Behaviour
- The session is a full screen view: a header with the logo and version, two columns and the status line as footer.
- The left column shows the command input at the top (below the header) with the output below it. PageUp and PageDown scroll the output.
- The right column shows today's date, a workday progress bar (based on booked work time vs. `work_time`, breaks excluded) and the tasks booked today with `Start`, `Tags` and `Message` columns (break entries show `BREAK` in `Tags` with no message). It is hidden in terminals narrower than 100 columns.
- The task picker and the settings dialog open on top of the view.
- The theme can be switched live via the `theme` [setting](settings.md) (`default`, `light`, `mono`).
- `wdc` without a command starts the session. `wdc <command>` works as before.
- Commands start with `/` and take the same arguments and options as on the command line, for example `/start 0900 -t dev -m "code review"`.
- `/calc`, `/start`, `/end`, `/list`, `/info`, `/amend`, `/export`, `/date`, `/break`, `/help`, `/exit`.
- `/date YYYY-MM-DD` selects the working date of the session, `/date` returns to today. It is the default date of `/start`, `/end`, `/list`, `/export` and the task picker, and is shown in the prompt. `-d` still overrides it.
- `/start` without a start time uses the current time, including when only options like `-t` or `-m` are given. `/end` without `-e` already uses the current time.
- `/break [hhmm]` ends the active task and starts a break entry (tagged `break`), switching the mode to `[Break]`. Without a time, the current time is used. While on break (and no dialog is open), a large countdown timer displays the remaining time from the `break_duration` setting (showing `-MM:SS` once overdue). Starting a new task ends the break and switches back to `[Working]`. Calling `/end` ends the break and switches to `[Idle]`. Both dismiss the countdown.
- A status line shows the current mode on the left in square brackets (`[Working]` when a work task is running, `[Break]` when a break is running, `[Idle]` otherwise), the running task's elapsed time (`00:MM:SS` for the first 15 minutes, then `HH:MM`, plus tags and message) and the remaining work time for today based on booked work tasks (breaks excluded) and the `work_time` [setting](settings.md) (`Remaining HH:MM`, `Done`, or `Overtime HH:MM`).
- `/info` and `/amend` without an id open a picker with the tasks of the working date. For `/amend` without options the chosen id is put into the prompt to add them.

Changes to existing commands, also outside the session:
- `start` ends the running task of the same day at the new start time, unless that task started later.
- `end` ends the running task of the day, which is the open task with the latest start.
- Built with `prompt_toolkit`, which becomes a new runtime dependency.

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
