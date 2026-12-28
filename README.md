![Logo](doc/logo/cover.png)

![CI](https://github.com/dejanfajfar/wdc/workflows/CI/badge.svg)
[![PyPI version](https://badge.fury.io/py/wdc.svg)](https://badge.fury.io/py/wdc)

# WDC

***Log work effortlessly***

## About

### Inspiration

Every company uses its own time tracking program. Sometimes as an freelancer I have to fill out multiple at once.
If you are lucky those time tracking tools are actually useful and do not require exceeded effort to operate.

Sadly from my experience this is not always the case...

Another _inspiration_ was to answer the question: How long do I have to work today?

### Goals

**WDC** has the following goals in no particular order:

- Easy to use (if possible)
- Calculate the end time of the current work day
- Log basic work information
  - Start time
  - End time
  - A descriptive message
- Provide an easy way of grouping the logged work information
- Export the logged items

### Description

Because this is **my** tool, I have opted for a CLI tool that can be used on all systems.
In order to achieve this **WDC** is written in python, which is readily available on all platforms.

Tasks are stored locally in your home folder, one file per month. See [Data and limitations](#data-and-limitations).

## Changelog

The changelog can be found [here](CHANGELOG.md)

## Installation

**WDC** requires Python 3.11 or newer.

### From source code

Clone the repository:

```bash
git clone https://github.com/dejanfajfar/wdc.git .
```

Then run the following in the directory containing the ```setup.py``` file

```bash
pip install .
```

### Using PIP

> It is assumed that you have python and PIP installed

**WDC** is published as openly accessible package on [pypi.org/project/wdc/](https://pypi.org/project/wdc/).

Because of this it can be easilly installed using _pip_

```bash
$ pip install wdc
```

## Formatting time

In order to make **wdc** faster usable from the CLI we opted to represent time and dates is a optimized format.

Details can be read at [Date and Time format wiki page](https://github.com/dejanfajfar/wdc/wiki/time-and-date)

**Samples**

25th of October 2020 ==> 2020-10-25

11:30am ==> 1130

4:30pm ==> 1630

...

## Interactive mode

Run ```wdc``` without a command to start a session. Enter the commands with a leading ```/```, with the same options as on the command line:

```
wdc> /start 0900 -t dev -m 'code review'
wdc> /end -e 1030
```

- The view is full screen: a header with logo and version, the command output and input on the left, today's tasks on the right and the status line at the bottom. The right column is hidden below 100 columns. PageUp and PageDown scroll the output.
- The status line shows the current mode (`[Working]` / `[Break]` / `[Idle]`), the running task's elapsed time and the remaining work time based on today's booked work tasks (breaks excluded) and the `work_time` setting.
- ```/pause [hhmm]``` ends the active task and starts a break; starting a new task returns to `[Working]`, ```/end``` ends the break and switches to `[Idle]`.
- ```/info``` and ```/amend``` without an id let you pick a task.
- ```/date 2020-10-25``` selects the working date, ```/date``` returns to today.
- Commands, options, tags and task ids are completed, and the input history is kept in ```~/.wdc/history```.
- ```/help``` lists the commands, ```/exit``` or Ctrl+D leaves the session.

## Settings

The settings are used by ```calc``` and the status line. ```wdc settings``` lists them. In interactive mode ```/settings``` opens a dialog to edit them.

```bash
wdc settings set work_time 0800
wdc settings set break_duration 45
wdc settings reset work_time
```

| Name | Default | Description |
|---|---|---|
| ```work_time``` | ```0745``` | Duration of a workday (hhmm) |
| ```break_duration``` | ```30``` | Duration of the break in minutes |
| ```theme``` | ```default``` | Interactive mode theme (```default```, ```light```, ```mono```) |

The values are stored in ```~/.wdc/settings.toml```.

## Commands

**WDC** supports the following command:

- ```wdc calc``` - Calculate the end time of the working day.

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-calc#calc-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-calc#examples)
- ```wdc start``` - Start a new work task

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-start#start-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-start#examples)
- ```wdc end``` - Adds an end time to the running task of a day

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-end#end-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-end#examples)
- ```wdc list``` - List logged tasks

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-list#list-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-list#examples)
- ```wdc amend``` - Edit existing tasks

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-amend#amend-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-amend#examples)
- ```wdc info``` - View information about logged tasks

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-info#info-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-info#examples)
- ```wdc export``` - Export tasks information

  [Documentation](https://github.com/dejanfajfar/wdc/wiki/com-export#export-command) | [Samples](https://github.com/dejanfajfar/wdc/wiki/com-export#examples)
- ```wdc statw [YYYY-Www]``` - Show work time for an ISO week (Monday through Sunday).
- ```wdc statm [YYYYMM]``` - Show work time for a calendar month.

### Weekly and monthly statistics

```bash
wdc statw 2020-W53   # 28 December 2020 through 3 January 2021
wdc statm 202101     # January 2021
```

Omit the argument for the current week or month. In interactive mode, ```/statw``` and ```/statm``` use the working date selected with ```/date```.

Each day shows its first start, last recorded end and sum of task durations. Gaps and breaks do not count.
Open tasks contribute ```00:00```. Only the latest version of each task counts, even if it moved to another month.
The second table shows time per tag. A task with two tags counts once in the total and in full under each tag.

## Data and limitations

Tasks are stored in ```~/.wdc/YYYYMM.csv```, one file per month. The fields are separated by ```;``` and there is no header row:

```
id;date;start;end;tags;message;timestamp
```

```start```, ```end``` and ```amend``` only add lines to these files. The line with the newest timestamp is the current version of a task, the others are its history.

Known limitations:

- ```info``` and ```amend``` fail if ```~/.wdc``` does not exist yet.
- An invalid date passed to ```-d``` is replaced by today without a warning.
- Avoid ```;```, ```|```, quotes and line breaks in messages and tags, they can corrupt the stored data.
- ```list``` does not always show tasks in order of their start time.
- After moving a task to another month with ```amend``` the old version is still listed on the old date.
- Overlapping tasks and end times before the start time are not detected.

## Development

```bash
make shell   # open a shell with the virtual environment, creating it if needed
make init    # install or update dependencies
make test    # run the unit tests
make lint    # run flake8
```

Run the application from source with ```python -m wdc.runner```.

## Releasing

Pushing a version tag such as ```0.4.13``` publishes the release to GitHub, PyPI and Docker Hub. The same can be done by running the _Release_ workflow manually on GitHub.
