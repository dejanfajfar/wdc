# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- Full screen interactive mode, started with ```wdc```
- ```settings``` command to configure the work time and break duration used by ```calc``` and the status line, editable in a dialog in interactive mode
- ```start``` ends the running task
- ```end``` ends the running task of the day instead of the last written entry, and no longer fails without tasks
- New tasks get the time of writing as timestamp
- A task moved to another day of the same month is no longer listed on the old day

### Changed
- Updated GitHub Actions; releases are now published from a version tag or a manual run
- Updated development dependencies; CI tests Python 3.11 to 3.14
- Python 3.11 or newer is now required; raised the minimum versions of runtime libraries

### Fixed
- Documentation and command help now match the behaviour of the application
- ```wdc --version``` shows the real version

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
