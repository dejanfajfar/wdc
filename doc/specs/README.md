# Specs

One file per feature, based on [`_template.md`](_template.md), which follows this
[feature spec template](https://github.com/virus5945/spec-templates/blob/main/templates/feature-spec.md).

- **Implemented** specs describe how the application behaves today. Known defects are listed under "Edge Cases".
- **Draft** specs describe planned work and may contain open questions.
- A criterion is checked once the application meets it.

## Implemented

| Spec | Feature |
|---|---|
| [calc](calc.md) | Calculate the end of the workday |
| [start](start.md) | Log a new task |
| [end](end.md) | Set the end time of a task |
| [list](list.md) | Show the tasks of a day |
| [info](info.md) | Show a task and its history |
| [amend](amend.md) | Change a task |
| [export](export.md) | Export to JSON or CSV |
| [storage](storage.md) | Local data storage |
| [date-and-time](date-and-time.md) | Input formats |
| [interactive-mode](interactive-mode.md) | Interactive session |
| [settings](settings.md) | View and change settings |

## Draft

| Spec | Feature | Source |
|---|---|---|
| [statistics](statistics.md) | Weekly and monthly statistics | issue #15 |
| [task-duration](task-duration.md) | Duration of a task | `doc/TODO.md` |
| [list-rounded-table](list-rounded-table.md) | Rounded table for `list` | `doc/TODO.md` |
| [info-task-picker](info-task-picker.md) | Select a task from a menu | `doc/TODO.md` |
