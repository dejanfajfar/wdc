from collections import Counter
from dataclasses import dataclass, field
from typing import List, Optional

from wdc.helper.io import read_all_tasks, read_every_task, write_task, find_tasks, array_to_tags_string
from wdc.classes import WdcTask
from wdc.helper.hash import generate_hash
from wdc.time import WdcTime, today, is_date_valid, is_time_valid, timestamp

BREAK_TAG = 'break'


def is_break(task: WdcTask) -> bool:
    return any(tag.strip().lower() == BREAK_TAG for tag in task.tags.split(','))


def task_minutes(task: WdcTask, open_end: Optional[int] = None) -> int:
    start = int(task.start[:2]) * 60 + int(task.start[2:4])
    end = int(task.end[:2]) * 60 + int(task.end[2:4]) if task.end else open_end
    return max(end - start, 0) if end is not None else 0


@dataclass
class DayStatistics:
    start: str
    end: str = ''
    minutes: int = 0
    tags: Counter[str] = field(default_factory=Counter)


def work_statistics(first: str, last: str) -> dict[str, DayStatistics]:
    days = {}
    # An amendment can move a task to a different monthly file.
    for task in latest_versions(read_every_task()):
        if not first <= task.date <= last or is_break(task):
            continue

        day = days.setdefault(task.date, DayStatistics(task.start))
        day.start = min(day.start, task.start)
        day.end = max(day.end, task.end)
        minutes = task_minutes(task)
        day.minutes += minutes
        for tag in {tag.strip() for tag in task.tags.split(',') if tag.strip()}:
            day.tags[tag] += minutes

    return days


class WdcTaskInfo(object):
    def __init__(self, tasks: List[WdcTask]):
        self._raw_tasks = tasks
        self._raw_tasks.sort(key=lambda t: int(t.timestamp), reverse=True)

    @property
    def current(self) -> WdcTask:
        if len(self._raw_tasks) > 0:
            return self._raw_tasks[0]
        else:
            return None

    @property
    def is_valid(self):
        return True

    @property
    def history(self) -> List[WdcTask]:
        if len(self._raw_tasks) > 1:
            return self._raw_tasks[1:]
        else:
            return []


def sort_by_time(tasks: List[WdcTask], descending: bool = False) -> List[WdcTask]:
    return sorted(tasks, key=lambda t: hash(WdcTime(t.start)), reverse=descending)


def latest_versions(tasks: List[WdcTask]) -> List[WdcTask]:
    latest = {}
    for task in tasks:
        if task.id not in latest or int(latest[task.id].timestamp) <= int(task.timestamp):
            latest[task.id] = task

    return list(latest.values())


def running_task(date: str, not_after: str = '2359') -> Optional[WdcTask]:
    """The open task of the day with the latest start which is not later than not_after"""
    candidates = [t for t in latest_versions(read_all_tasks(date))
                  if t.date == date and t.end == '' and t.start[:4] <= not_after[:4]]

    return max(candidates, key=lambda t: (t.start[:4], int(t.timestamp)), default=None)


def start_work_task(start_time: str, end_time: str, tags: List[str], description: str,
                    date: str) -> Optional[WdcTask]:
    start = WdcTime(start_time)
    end = WdcTime(end_time) if end_time else None

    # If a date is provided then it has to be valid
    if not is_date_valid(date) and date != '':
        raise ValueError(f'{date} is not a valid date format')
    # When no date is provided then we assume "today"
    date = date if date else today()

    row_id = generate_hash(f'{start_time}{end_time}{description}')

    task_data = WdcTask(
        id=row_id,
        date=date,
        start=str(start),
        end=str(end) if end is not None else '',
        tags=array_to_tags_string(tags),
        description=description
    )

    previous = running_task(date, str(start))

    if previous:
        previous.end = str(start)
        previous.timestamp = timestamp()
        write_task(previous)

    write_task(task_data)

    return previous


def end_last_task(date: str, time: str) -> Optional[WdcTask]:
    if not is_date_valid(date):
        raise ValueError(f'{date} is not a valid date format')

    if time == '':
        time = str(WdcTime.now())

    if not is_time_valid(time):
        raise ValueError(f'{date} is not a valid date format')

    task = running_task(date)

    if task:
        task.end = time
        task.timestamp = timestamp()
        write_task(task)

    return task


def list_tasks(date: str, show_all: bool) -> List[WdcTask]:
    if not is_date_valid(date):
        raise ValueError(f'{date} is not a valid date format')

    tasks = read_all_tasks(date)

    if show_all:
        return sorted([t for t in tasks if t.date == date], key=lambda t: int(t.timestamp))

    return sort_by_time([t for t in latest_versions(tasks) if t.date == date])


def get_task_info(task_id: str) -> WdcTaskInfo:
    if task_id == '':
        return None
    tasks = find_tasks(task_id)

    if not tasks:
        return None

    return WdcTaskInfo(tasks)


def amend_task(task_id: str, tags: List[str] = [], start: str = '', end: str = '', message: str = '', date: str = ''):
    if start != '' and not is_time_valid(start):
        raise ValueError(f'The start time {start} is not a valid time')

    if end != '' and not is_time_valid(end):
        raise ValueError(f'The end time {end} is not a valid time')

    if date != '' and not is_time_valid(date):
        raise ValueError(f'The given date {date} is not valid')

    task_info = get_task_info(task_id)

    if task_info is None:
        raise ValueError(f'The given task id {task_id} did not resolve to a task')

    task = task_info.current

    task.timestamp = timestamp()
    task.tags = array_to_tags_string(tags) if tags else task.tags
    task.start = start if is_time_valid(start) else task.start
    task.end = end if is_time_valid(end) else task.end
    task.description = message if message else task.description
    task.date = date if is_date_valid(date) else task.date

    write_task(task)
