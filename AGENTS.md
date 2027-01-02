# AGENTS.md

`wdc` is a single-user command line work time logger written in Python (3.11+), published to PyPI and Docker Hub.

## Commands

Work inside a virtual environment (`python -m venv venv && source venv/bin/activate`).

- `make` lists all targets; give new targets a `## description`
- `make shell` opens a shell with the venv active, creating the venv if needed
- `make init` installs the dependencies from `requirements.txt`
- `make test` runs the `unittest` suite (`tests/*_tests.py`)
- `make lint` runs `flake8`
- `python -m wdc.runner <command>` runs the app from source
- `make dist` builds the source and wheel packages

`make pep8` and `make ci` rewrite files with `autopep8`.

Run `make lint test` before considering a change done.

The app reads and writes `~/.wdc`. When trying it out, set `HOME` to a temporary directory so real data is not touched.

## Layout

- `wdc/runner.py`: `click` commands, input validation and output
- `wdc/interactive.py`: interactive session, completion and status line, runs the `click` commands
- `wdc/tui.py`: full screen view of the interactive mode (`prompt_toolkit`)
- `wdc/themes.py`: theme definitions for the interactive mode (`default`, `light`, `mono`)
- `wdc/settings_dialog.py`: settings dialog of the interactive mode
- `wdc/controller/`: task logic (`work_day.py`), export (`export_import.py`) and settings (`settings.py`, new settings go into `SETTINGS`)
- `wdc/helper/io.py`: CSV persistence
- `wdc/classes.py`: `WdcTask`
- `wdc/time.py`: date and time validation, `WdcTime`
- `wdc/calculator.py`: workday end calculation

New packages must be added to `packages` in `setup.py`.

## Data format

Tasks are stored in `~/.wdc/YYYYMM.csv`, `;` separated, without a header: `id;date;start;end;tags;message;timestamp`.

The files are append only. The line with the newest timestamp per id is the current version of a task.

Existing user files must stay readable. Ask before changing the format.

Known limitations are listed in `README.md` under "Data and limitations". Update that list when fixing one.

## Code style

- Follow `.editorconfig` and `.flake8`: 4 spaces, LF line endings, lines up to 119 characters
- Times are `hhmm` strings, dates are `YYYY-MM-DD`
- Test files are named `*_tests.py`; `freezegun` is used to fix the current time

## Specs

Every feature has a spec in `doc/specs/`, named `NNN-slug.md` with a permanent 3-digit ID, and indexed in `doc/specs/README.md`. Use the `wdc-spec` skill (`.opencode/skills/wdc-spec/SKILL.md`) when working on specs.

Collecting:

- A new feature or idea gets its own `NNN-slug.md` file based on `doc/specs/_template.md`, with status `Draft`, and a row in the index
- Put undecided points under "Open Questions" instead of guessing

Implementing:

- Write or update the spec before changing code, and resolve its open questions with the user first
- Stay within the "Functional Requirements" and "Non-goals"
- Cover the acceptance criteria and edge cases with tests
- Tick a criterion only once the behaviour is verified
- When done, set the status to `Implemented` and move the row to the "Implemented" table in the index
- A bug fix updates the related criteria and "Edge Cases"

## Documentation

- Update `README.md`, `README-PYPI.md`, `README-DOCKER.md` and the command help when behaviour changes
- Add user visible changes to `CHANGELOG.md` under "Unreleased" (Keep a Changelog format)
- Command documentation lives in the GitHub wiki, a separate repository (`wdc.wiki.git`)

## Git and releases

- This repository uses trunk-based development, `master` is the trunk. Integrate small changes often and keep branches, if used, short-lived
- Keep `master` releasable: run `make lint test` before merging or pushing to it
- Merging or pushing to `master` does not release anything
- A new version is only released by increasing the version: push a tag higher than the latest one, such as `0.4.13`, which publishes to GitHub, PyPI and Docker Hub. The Release workflow can also be run manually with the new version
- Never push tags or run the Release workflow without being asked
- Runtime dependencies are declared in `setup.py`, development pins in `requirements.txt`
- `origin/feature/stats` is an unmerged rewrite of parts of the core. Its statistics features are tracked in issue #15
