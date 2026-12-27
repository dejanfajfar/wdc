import shlex
from datetime import datetime
from typing import Callable, List, Optional

import click
from prompt_toolkit.completion import Completer, Completion

from wdc.controller.settings import SETTINGS, get_setting
from wdc.controller.work_day import list_tasks, running_task
from wdc.helper import io
from wdc.time import WdcTime, is_time_valid, today

BREAK_TAG = 'break'
SESSION_COMMANDS = {
    'date': 'Select the working date, without argument today',
    'pause': 'End the active task and start a break',
    'help': 'Show the commands or the help of a command',
    'exit': 'Leave the session'
}
DATE_COMMANDS = ['start', 'end', 'list', 'export']
PICKER_COMMANDS = ['info', 'amend']


def is_break(task) -> bool:
    return BREAK_TAG in [tag.strip().lower() for tag in task.tags.split(',') if tag.strip()]


def format_time(time: str) -> str:
    return f'{time[0:2]}:{time[2:4]}'


def format_elapsed(start: str, now: Optional[datetime] = None) -> str:
    current = now or datetime.now()
    started = current.replace(hour=int(start[0:2]), minute=int(start[2:4]), second=0, microsecond=0)
    seconds = max(int((current - started).total_seconds()), 0)

    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)

    if seconds < 15 * 60:
        return f'00:{minutes:02d}:{secs:02d}'

    return f'{hours:02d}:{minutes:02d}'


def booked_work_minutes(tasks, now: Optional[datetime] = None) -> int:
    current = now or datetime.now()
    now_minutes = current.hour * 60 + current.minute

    booked_minutes = 0
    for task in tasks:
        if is_break(task):
            continue
        start_minutes = int(task.start[0:2]) * 60 + int(task.start[2:4])
        if task.end:
            end_minutes = int(task.end[0:2]) * 60 + int(task.end[2:4])
        else:
            end_minutes = now_minutes
        booked_minutes += max(end_minutes - start_minutes, 0)

    return booked_minutes


def remaining_work_text(tasks, work_time: str, now: Optional[datetime] = None) -> str:
    target_minutes = int(work_time[0:2]) * 60 + int(work_time[2:4])
    remaining = target_minutes - booked_work_minutes(tasks, now)
    if remaining > 0:
        hours, mins = divmod(remaining, 60)
        return f'Remaining {hours:02d}:{mins:02d}'

    if remaining == 0:
        return 'Done'

    hours, mins = divmod(-remaining, 60)
    return f'Overtime {hours:02d}:{mins:02d}'


def status_fragments():
    try:
        date = today()
        tasks = list_tasks(date, False)

        if not tasks:
            return [('class:mode.idle', ' [Idle] '), ('', ' No tasks today')]

        current = running_task(date)
        if current:
            if is_break(current):
                badge = ('class:mode.break', ' [Break] ')
                details = [format_elapsed(current.start)]
            else:
                badge = ('class:mode.working', ' [Working] ')
                details = [format_elapsed(current.start)]
                if current.tags:
                    details.append(f'[{current.tags}]')
                if current.description:
                    details.append(current.description)
            status = ' ' + ' '.join(details)
        else:
            badge = ('class:mode.idle', ' [Idle] ')
            status = ''

        remaining = remaining_work_text(tasks, get_setting('work_time'))

        return [badge, ('', f'{status} | {remaining}')]
    except Exception:
        return [('', ' Cannot read the tasks or settings')]


def status_line() -> str:
    return ''.join(text for _, text in status_fragments()).replace('  ', ' ')


def option_takes_value(command: click.Command, name: str) -> bool:
    return any(isinstance(p, click.Option) and name in p.opts and not p.is_flag for p in command.params)


def has_positional(command: click.Command, args: List[str]) -> bool:
    skip = False
    for arg in args:
        if skip:
            skip = False
        elif arg.startswith('-'):
            skip = option_takes_value(command, arg)
        else:
            return True

    return False


def settings_candidates(command: click.Group, words: List[str]):
    if len(words) == 1:
        return [(action, c.help) for action, c in command.commands.items()]

    if len(words) == 2:
        return [(name, setting.description) for name, setting in SETTINGS.items()]

    return []


class WdcCompleter(Completer):
    def __init__(self, cli: click.Group):
        self._cli = cli

    def candidates(self, words: List[str], current: str):
        if not words:
            commands = {name: c.help for name, c in self._cli.commands.items()}
            commands.update(SESSION_COMMANDS)
            return [(f'/{name}', commands[name]) for name in sorted(commands)]

        name = words[0].lstrip('/')

        if name == 'help':
            return [(command, '') for command in sorted(self._cli.commands)]

        command = self._cli.commands.get(name)
        if not command:
            return []

        if name == 'settings':
            return settings_candidates(command, words)

        if words[-1] in ('-t', '--tag'):
            tags = {tag for task in io.read_every_task() for tag in task.tags.split(',') if tag}
            return [(tag, '') for tag in sorted(tags)]

        if option_takes_value(command, words[-1]):
            return []

        if current.startswith('-'):
            return [(opt, p.help) for p in command.params if isinstance(p, click.Option) for opt in p.opts]

        if name in PICKER_COMMANDS and not has_positional(command, words[1:]):
            tasks = {task.id: task for task in io.read_every_task()}
            return [(t.id, f'{t.date} {format_time(t.start)} {t.description}') for t in reversed(tasks.values())]

        return []

    def get_completions(self, document, complete_event):
        # A completion which finishes after the input was sent would otherwise stay open
        if not document.text_before_cursor and not complete_event.completion_requested:
            return

        words = document.text_before_cursor.split()
        current = ''
        if words and not document.text_before_cursor[-1].isspace():
            current = words.pop()

        try:
            candidates = self.candidates(words, current)
        except Exception:
            return

        for text, description in candidates:
            if text.startswith(current):
                yield Completion(text, start_position=-len(current), display_meta=description or '')


class Session(object):
    def __init__(self, cli: click.Group, picker: Callable, settings_editor: Callable):
        self._cli = cli
        self._picker = picker
        self._settings_editor = settings_editor
        # None follows the current day, also past midnight
        self.date: Optional[str] = None
        self.prefill = ''
        self.running = True

    @property
    def working_date(self) -> str:
        return self.date or today()

    @property
    def prompt(self) -> str:
        return f'wdc {self.date}> ' if self.date else 'wdc> '

    def handle(self, line: str) -> None:
        self.safely(self._dispatch, line.strip())

    def safely(self, action: Callable, argument: str) -> None:
        try:
            action(argument)
        except click.ClickException as error:
            error.show()
        except (click.Abort, KeyboardInterrupt):
            click.echo('Aborted')
        except Exception as error:
            click.secho(f'Error: {error}', fg='red')

    def _dispatch(self, line: str) -> None:
        if not line:
            return

        if not line.startswith('/'):
            click.echo('Commands start with /, see /help')
            return

        args = shlex.split(line[1:])
        if not args:
            self._help([])
            return

        name, args = args[0], args[1:]

        if name == 'exit':
            self.running = False
        elif name == 'help':
            self._help(args)
        elif name == 'date':
            self._select_date(args)
        elif name == 'pause':
            self._pause(args)
        elif name == 'settings' and not args:
            self._settings_editor()
        elif name in self._cli.commands:
            self._run(name, args)
        else:
            click.echo(f'Unknown command /{name}, see /help')

    def _help(self, args: List[str]) -> None:
        if args:
            self._run(args[0].lstrip('/'), ['--help'])
            return

        commands = {name: c.help for name, c in self._cli.commands.items()}
        commands.update(SESSION_COMMANDS)
        for name in sorted(commands):
            click.echo(f'  /{name:<8} {commands[name]}')

    def _select_date(self, args: List[str]) -> None:
        if not args:
            self.date = None
            return

        try:
            date = datetime.strptime(args[0], '%Y-%m-%d').strftime('%Y-%m-%d')
        except ValueError:
            click.echo(f'{args[0]} is not a valid date, use YYYY-MM-DD')
            return

        self.date = None if date == today() else date

    def _pause(self, args: List[str]) -> None:
        start_time = args[0] if args else str(WdcTime.now())
        if not is_time_valid(start_time):
            click.echo(f'{start_time} is not a valid time, use hhmm')
            return

        current = running_task(self.working_date)
        if current and is_break(current):
            click.echo('Already on break')
            return

        self._run('start', [start_time, '-t', BREAK_TAG])

    def _run(self, name: str, args: List[str]) -> None:
        command = self._cli.commands.get(name)

        if name in PICKER_COMMANDS and '--help' not in args and not has_positional(command, args):
            tasks = list_tasks(self.working_date, False)
            if not tasks:
                click.echo('No tasks found')
                return

            self._picker(tasks, lambda task_id: self._run_picked(name, args, task_id))
            return

        if name == 'start' and '--help' not in args and not has_positional(command, args):
            args = [str(WdcTime.now())] + args

        defaults = {command_name: {'date': self.working_date} for command_name in DATE_COMMANDS}
        self._cli.main([name] + args, prog_name='wdc', standalone_mode=False, default_map=defaults, obj={})

    def _run_picked(self, name: str, args: List[str], task_id: str) -> None:
        if name == 'amend' and not args:
            self.prefill = f'/amend {task_id} '
            return

        self._run(name, [task_id] + args)
