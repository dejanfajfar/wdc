# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- ```statw``` and ```statm``` show work time by day and tag for an ISO week or a calendar month, including in interactive mode
- Full-screen interactive mode started with ```wdc```, featuring:
  - Sticky header with logo and version, status footer with mode indicator (```[Working]``` / ```[Break]``` / ```[Idle]```), live elapsed-time ticker (```00:MM:SS``` for the first 15 minutes, then ```HH:MM```) and remaining work time countdown based on booked work tasks
  - Two-column layout with command output and input on the left (scrollable with PageUp/PageDown) and today's booked tasks on the right (hidden below 100 columns)
  - Slash commands (```/calc```, ```/start```, ```/end```, ```/list```, ```/info```, ```/amend```, ```/export```, ```/settings```, ```/date```, ```/break```, ```/help```, ```/exit```)
  - ```/date``` to select the working date for the session
  - ```/break [hhmm]``` to end the active task and start a break (tagged ```break```), pausing the remaining work time countdown and showing a large live countdown from ```break_duration```
  - Optional start time for ```/start``` (defaults to the current time, same as ```/end``` without ```-e```)
  - Task picker for ```/info``` and ```/amend``` when no task id is given
  - Autocomplete for commands, options, tags, task ids and settings, plus persistent input history in ```~/.wdc/history```
- ```settings``` command (and ```/settings``` modal dialog in interactive mode) to view, edit and reset ```work_time```, ```break_duration``` and ```theme``` in ```~/.wdc/settings.toml```
- Live theming for interactive mode (```default```, ```light```, ```mono```) via the ```theme``` setting
- ```prompt_toolkit``` runtime dependency
- Feature specifications in ```doc/specs/```

### Changed
- ```start``` now automatically ends the running task of the same day (unless that task started later)
- Updated GitHub Actions; releases are now published from a version tag or a manual run
- Updated development dependencies; CI tests Python 3.11 to 3.14
- Python 3.11 or newer is now required; raised the minimum versions of runtime libraries
- ```make``` now lists available targets by default, ```make shell``` opens a shell with the venv active, and ```make install``` uses ```pip install .```

### Fixed
- ```end``` now ends the running task of the day instead of the last written entry, and shows a warning when there is no running task or month file
- New tasks get the time of writing as their timestamp instead of the time the module was loaded
- A task moved to another day within the same month is no longer listed on the old day
- ```info``` and ```amend``` no longer fail when ```~/.wdc``` does not exist yet
- Source distribution packages now include ```version``` and ```README-PYPI.md``` via ```MANIFEST.in```
- ```wdc --version``` shows the real version instead of ```0.1```
- Documentation and command help now match the behaviour of the application

## [0.4.12]
### Changed
- Adjusted the release pipeline

## [0.4.11]
### Fixed
- The image on the PYPI readme page is now linked to the RAW file on GitHub

### Add
- Playground docker image on docker hub

## [0.4.10]
### Add
- ```export``` command

### Fixed
- Tasks with no history do not cause error on ```info``` command

### Changed
- Moved documentation to the wiki

## [0.3.9]
### Add
- ```amend``` command

### Changed
- Work item tags are now sorted alphabetically

## [0.2.7]
### Fix
- ```list``` command does not throw error if no tasks have been recorder yet
- ```list``` command now shows the last state of the task and not the oldest one

### Changed
- The error and warning output is now colored and texts changed

## [0.2.4]
### Add
- ```info``` command

## [0.1.3]
### Add
- ```calc``` command
- ```start``` command
- ```list``` command
