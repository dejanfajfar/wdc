# Specs

One file per feature, named `NNN-slug.md` with a permanent 3-digit sequential ID, based on
[`_template.md`](_template.md).

- IDs never change when a spec moves from **Draft** to **Implemented**.
- **Implemented** specs describe how the application behaves today. Known defects are listed under "Edge Cases".
- **Draft** specs describe planned work and may contain open questions.
- A criterion is checked once the application meets it.
- Use the `wdc-spec` skill (`.opencode/skills/wdc-spec/SKILL.md`) when creating or updating specs.

## Implemented

| ID | Spec | Feature | Availability |
|---|---|---|---|
| 001 | [001-calc](001-calc.md) | Calculate the end of the workday | CLI, Interactive |
| 002 | [002-start](002-start.md) | Log a new task | CLI, Interactive |
| 003 | [003-end](003-end.md) | Set the end time of a task | CLI, Interactive |
| 004 | [004-list](004-list.md) | Show the tasks of a day | CLI, Interactive |
| 005 | [005-info](005-info.md) | Show a task and its history | CLI, Interactive |
| 006 | [006-amend](006-amend.md) | Change a task | CLI, Interactive |
| 007 | [007-export](007-export.md) | Export to JSON or CSV | CLI, Interactive |
| 008 | [008-storage](008-storage.md) | Local data storage | Internal |
| 009 | [009-date-and-time](009-date-and-time.md) | Input formats | CLI, Interactive |
| 010 | [010-interactive-mode](010-interactive-mode.md) | Interactive session | Interactive |
| 011 | [011-settings](011-settings.md) | View and change settings | CLI, Interactive |

## Draft

| ID | Spec | Feature | Availability | Source |
|---|---|---|---|---|
| 012 | [012-statistics](012-statistics.md) | Weekly and monthly statistics | CLI, Interactive | issue #15 |
| 013 | [013-task-duration](013-task-duration.md) | Duration of a task | TBD | `doc/TODO.md` |
| 014 | [014-list-rounded-table](014-list-rounded-table.md) | Rounded table for `list` | CLI, Interactive | `doc/TODO.md` |
| 015 | [015-info-task-picker](015-info-task-picker.md) | Select a task from a menu | CLI | `doc/TODO.md` |
