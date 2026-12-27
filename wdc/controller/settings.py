import re
from dataclasses import dataclass
from typing import Callable, Tuple, Union

from wdc.helper.io import read_settings, write_settings
from wdc.themes import THEME_NAMES

Value = Union[str, int]


def parse_work_time(value: str) -> str:
    if not re.fullmatch(r'([01][0-9]|2[0-3])[0-5][0-9]', value):
        raise ValueError(f'{value} is not a valid time, use hhmm')

    return value


def parse_break_duration(value: str) -> int:
    if not re.fullmatch(r'[0-9]{1,3}', value):
        raise ValueError(f'{value} is not a valid break duration, use minutes from 0 to 999')

    return int(value)


def parse_theme(value: str) -> str:
    name = value.lower()
    if name not in THEME_NAMES:
        raise ValueError(f'{value} is not a valid theme, available are: {", ".join(THEME_NAMES)}')

    return name


@dataclass(frozen=True)
class Setting(object):
    default: Value
    description: str
    parse: Callable[[str], Value]
    choices: Tuple[str, ...] = ()


SETTINGS = {
    'work_time': Setting('0745', 'Duration of a workday (hhmm)', parse_work_time),
    'break_duration': Setting(30, 'Duration of the break in minutes', parse_break_duration),
    'theme': Setting('default', f'Interactive mode theme ({", ".join(THEME_NAMES)})', parse_theme, THEME_NAMES)
}


def find_setting(name: str) -> Setting:
    if name not in SETTINGS:
        raise ValueError(f'Unknown setting {name}, available are: {", ".join(SETTINGS)}')

    return SETTINGS[name]


def get_setting(name: str) -> Value:
    setting = find_setting(name)
    stored = read_settings()

    return setting.parse(str(stored[name])) if name in stored else setting.default


def set_setting(name: str, value: str):
    parsed = find_setting(name).parse(value)

    write_settings({**read_settings(), name: parsed})


def reset_setting(name: str):
    find_setting(name)
    stored = read_settings()

    if stored.pop(name, None) is not None:
        write_settings(stored)
