import csv
import json
import tomllib
from os import listdir
from os.path import isfile, join

import wdc.settings as settings
from wdc.classes import WdcTask, to_array, to_task
from wdc.time import is_date_valid, to_date_no_day
from pathlib import Path
from typing import List

HOME_DIR_PATH = Path.joinpath(Path.home(), settings.HOME_DIR)


def array_to_tags_string(tags: List[str]) -> str:
    tags.sort()
    return ','.join(map(str, tags))


def task_file_path(date: str):
    if not is_date_valid(date):
        raise ValueError(f'{date} is not a valid date')

    return Path.joinpath(HOME_DIR_PATH, f'{to_date_no_day(date)}.csv')


def write_task(task: WdcTask):
    HOME_DIR_PATH.mkdir(parents=True, exist_ok=True)

    with open(str(task_file_path(task.date)), 'a', newline='') as file:
        csv_writer = csv.writer(file, delimiter=';', quotechar='|', quoting=csv.QUOTE_MINIMAL)

        csv_writer.writerow(to_array(task))


def read_all_tasks(date: str) -> List[WdcTask]:
    if not is_date_valid(date):
        raise ValueError(f'{date} is not a valid date')

    file_path = task_file_path(date)

    if not file_path.exists():
        return []

    with open(str(file_path), 'r') as file:
        return list(map(lambda x: to_task(x), list(csv.reader(file, delimiter=';'))))


def read_every_task() -> List[WdcTask]:
    if not HOME_DIR_PATH.is_dir():
        return []

    all_files = [f for f in listdir(HOME_DIR_PATH) if isfile(join(HOME_DIR_PATH, f))]
    work_day_files = sorted(filter(lambda f: f.endswith('csv'), all_files))

    ret_val = []
    for file in work_day_files:
        with open(Path.joinpath(HOME_DIR_PATH, file), 'r') as openFile:
            ret_val.extend(map(lambda x: to_task(x), list(csv.reader(openFile, delimiter=';'))))

    return ret_val


def find_tasks(task_id: str) -> List[WdcTask]:
    ret_val = [task for task in read_every_task() if task.id == task_id]

    return sorted(ret_val, key=lambda t: int(t.timestamp))


def settings_file_path() -> Path:
    return Path.joinpath(HOME_DIR_PATH, settings.SETTINGS_FILE)


def read_settings() -> dict:
    path = settings_file_path()

    if not path.exists():
        return {}

    try:
        with open(str(path), 'rb') as file:
            return tomllib.load(file)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f'{path} is damaged: {error}')


def write_settings(values: dict):
    HOME_DIR_PATH.mkdir(parents=True, exist_ok=True)

    lines = [f'{name} = {json.dumps(value)}\n' for name, value in values.items()]
    write_file(''.join(lines), str(settings_file_path()))


def write_file(content: str, path: str):
    with open(path, 'w') as openFile:
        openFile.write(content)
