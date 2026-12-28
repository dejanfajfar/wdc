import os
import re
import sys
from calendar import monthrange
from datetime import date
from typing import List

import click

import termtables as tt
from colored import fg, bg, attr

from wdc.classes import WdcTask
from wdc.controller.settings import SETTINGS, get_setting, set_setting, reset_setting
from wdc.controller.export_import import export_tasks, ExportType
from wdc.controller.work_day import (start_work_task, list_tasks, end_last_task, WdcTaskInfo, get_task_info,
                                     amend_task, work_statistics)
from wdc.exceptions import WdcError
from wdc.interactive import format_time
from wdc.time import is_time_valid, is_date_valid, today, WdcTime
from wdc.tui import run_session
from wdc.version import app_version
from wdc.calculator import calc_workday_end


def setting_value(name):
    try:
        return get_setting(name)
    except ValueError as error:
        raise click.ClickException(str(error))


def validate_break_duration_callback(ctx, param, value):
    if value < 0:
        raise click.BadParameter(f'Provided break duration of {value} is not a valid break duration')
    else:
        return value


def validate_time_callback(ctx, param, value):
    if not param.required and value == '':
        return value
    if is_time_valid(value):
        return value
    else:
        raise click.BadParameter(f'{value} is not a valid time')


def validate_date_callback(ctx, param, value):
    if not param.required and value == '':
        return value
    if is_date_valid(value):
        return value
    else:
        return today()


def validate_taskid_callback(ctx, param, value):
    if not param.required and value == '':
        return value
    if value != '':
        return value
    else:
        raise click.BadParameter(f'{value} is not a valid task id')


def task_to_printout(task: WdcTask) -> List[str]:
    start = WdcTime(task.start)
    if task.end != '':
        end = WdcTime(task.end)

    return [
        task.id,
        task.date,
        f'{start.hours}:{start.minutes}',
        f'{end.hours}:{end.minutes}' if task.end != '' else task.end,
        task.tags,
        (task.description[:10] + '..') if task.description != '' else task.description
    ]


def task_to_history_print(task: WdcTask) -> List[str]:
    temp_list = task_to_printout(task)
    temp_list.pop(0)
    temp_list[4] = task.description

    temp_list.insert(0, task.timestamp)

    return temp_list


def print_warning(text):
    if not text:
        return

    print(f'{os.linesep}{fg(0)}{bg(214)}\u26a0 {text} {attr(0)}{os.linesep}')


def print_error(text):
    if not text:
        return

    print(f'{os.linesep}{fg(0)}{bg(202)}!! {text} {attr(0)}{os.linesep}')


def print_info(text: str) -> None:
    """
    Prints an information type message to the the stdout
    :param text: The text to be displayed as part of the info message.
                if provided empty string then nothing is displayed
    :return: Nothing
    """
    if not text:
        return

    print(f'{os.linesep}{fg(0)}{bg(164)}info: {text} {attr(0)}{os.linesep}')


def print_task_info(task_info: WdcTaskInfo):
    def print_section_header(text): return print(
        f'{os.linesep}{fg(0)}{bg(111)}{attr(1)}:: {text} {attr(0)}{os.linesep}')

    def print_task_attribute(attribute, value): return print(f'{attribute} :\t{value}')

    print_section_header('Current')
    current = task_info.current
    print_task_attribute('id         ', current.id)
    print_task_attribute('description', current.description)
    print_task_attribute('timestamp  ', current.timestamp)
    print_task_attribute('start      ', current.start)
    print_task_attribute('end        ', current.end)
    print_task_attribute('tags       ', current.tags)

    print_section_header('History')

    if not task_info.history:
        print_info('No history found')
    else:

        tt.print(
            list(map(lambda i: task_to_history_print(i), task_info.history)),
            header=['Timestamp', 'Date', 'Start', 'End', 'Tags', 'Description'],
            style=tt.styles.rounded_double
        )


def handle_error(error: WdcError) -> None:
    print_error(error)


@click.group(invoke_without_command=True)
@click.option('--debug/--no-debug', default=False)
@click.version_option(version=app_version(), prog_name='wdc')
@click.pass_context
def cli(ctx, debug):
    ctx.ensure_object(dict)

    ctx.obj['DEBUG'] = debug

    if ctx.invoked_subcommand is None:
        if sys.stdin.isatty() and sys.stdout.isatty():
            run_session(cli)
        else:
            click.echo(ctx.get_help())
            ctx.exit(2)


@cli.command()
@click.pass_context
@click.argument(
    'workday_start',
    type=str,
    callback=validate_time_callback)
@click.option(
    '-b',
    '--break_duration',
    default=lambda: setting_value('break_duration'),
    show_default='setting break_duration',
    callback=validate_break_duration_callback,
    type=int,
    help='The optional duration of the lunch break in minutes, must be a positive number')
@click.option(
    '-d',
    '--workday_duration',
    default=lambda: setting_value('work_time'),
    show_default='setting work_time',
    type=str,
    callback=validate_time_callback,
    help='The optional duration of the standard workday given in hhmm format')
def calc(ctx, workday_start, break_duration, workday_duration):
    """Calculate the end time of the working day"""
    wd_end = calc_workday_end(workday_start, break_duration, workday_duration)

    print(wd_end)


@cli.command()
@click.pass_context
@click.argument(
    'task_start',
    type=str,
    required=True)
@click.option(
    '-t',
    '--tag',
    multiple=True,
    default=[],
    show_default=True,
    help='Optional tags to be applied to the workday task')
@click.option(
    '-m',
    '--message',
    default='',
    show_default=True,
    type=str,
    help='The optional message to be associated with the workday task')
@click.option(
    '-e',
    '--end',
    default='',
    show_default=True,
    type=str,
    callback=validate_time_callback,
    help='The optional time at which the work task was finished')
@click.option(
    '-d',
    '--date',
    default='',
    show_default=True,
    required=True,
    callback=validate_date_callback,
    type=str,
    help='The date at which the task has happened')
def start(ctx, task_start, end, tag, message, date):
    """Start a new task"""
    if not is_time_valid(task_start):
        print_error(f'Start time {task_start} of the task is an impossible time')
        ctx.exit()

    previous = start_work_task(task_start, end, list(tag), message, date)

    if previous:
        print_info(f'Ended task {previous.id} at {task_start[:4]}')


@cli.command('list')
@click.pass_context
@click.option(
    '-d',
    '--date',
    callback=validate_date_callback,
    type=str,
    help='The date for which the tasks should be shown ')
@click.option(
    '-a',
    '--all',
    is_flag=True,
    default=False,
    help='Show duplicates of time entries'
)
def list_all(ctx, date, all):
    """List the tasks of a day"""
    tasks = list_tasks(date, all)

    tasks_to_print = []
    for task in tasks:
        tasks_to_print.append(task_to_printout(task))

    if not tasks:
        print_warning('No tasks found')
        ctx.exit()

    tt.print(
        tasks_to_print,
        header=['Id', 'Date', 'Start', 'End', 'Tags', 'Description'],
        style=tt.styles.thin_thick
    )


def format_duration(minutes: int) -> str:
    return f'{minutes // 60:02d}:{minutes % 60:02d}'


def print_statistics(first: date, last: date):
    days = work_statistics(first.isoformat(), last.isoformat())
    if not days:
        print_warning('No statistics for this period')
        return

    dates = sorted(days)
    print(f'Work time from {dates[0]} to {dates[-1]}')
    rows = []
    for day in dates:
        stats = days[day]
        rows.append([day, format_time(stats.start), format_time(stats.end) if stats.end else '',
                     format_duration(stats.minutes)])
    tt.print(rows, header=['Date', 'Start', 'End', 'Duration'], style=tt.styles.thin_thick)
    print(f'Total work time: {format_duration(sum(stats.minutes for stats in days.values()))}')

    tags = sorted({tag for stats in days.values() for tag in stats.tags})
    if tags:
        rows = [[day] + [format_duration(days[day].tags[tag]) if tag in days[day].tags else '' for tag in tags]
                for day in dates]
        tt.print(rows, header=['Date'] + tags, style=tt.styles.thin_thick)


@cli.command()
@click.argument('week', required=False)
@click.pass_context
def statw(ctx, week):
    """Show work time by day and tag for an ISO week (YYYY-Www, default: current week)."""
    if week is None:
        year, number, _ = date.fromisoformat(ctx.obj.get('working_date') or today()).isocalendar()
    elif re.fullmatch(r'[0-9]{4}-W[0-9]{2}', week):
        year, number = map(int, week.split('-W'))
    else:
        raise click.BadParameter('Use YYYY-Www', param_hint='WEEK')
    try:
        first = date.fromisocalendar(year, number, 1)
        last = date.fromisocalendar(year, number, 7)
    except ValueError:
        raise click.BadParameter('Use a valid ISO week (YYYY-Www)', param_hint='WEEK')
    print_statistics(first, last)


@cli.command()
@click.argument('month', required=False)
@click.pass_context
def statm(ctx, month):
    """Show work time by day and tag for a month (YYYYMM, default: current month)."""
    if month is None:
        first = date.fromisoformat(ctx.obj.get('working_date') or today()).replace(day=1)
    else:
        if not re.fullmatch(r'[0-9]{6}', month):
            raise click.BadParameter('Use YYYYMM', param_hint='MONTH')
        try:
            first = date.fromisoformat(month + '01')
        except ValueError:
            raise click.BadParameter('Use a valid month (YYYYMM)', param_hint='MONTH')
    print_statistics(first, first.replace(day=monthrange(first.year, first.month)[1]))


@cli.command()
@click.pass_context
@click.option(
    '-d',
    '--date',
    callback=validate_date_callback,
    type=str,
    help='The date for which the running task should be closed')
@click.option(
    '-e',
    '--end',
    default='',
    show_default=True,
    type=str,
    callback=validate_time_callback,
    help='The time at which the work task was finished')
def end(ctx, date, end):
    """End the running task of a day"""
    if not end_last_task(date, end):
        print_warning('No running task found')


@cli.command()
@click.pass_context
@click.argument(
    'task_id',
    type=str,
    callback=validate_taskid_callback)
def info(ctx, task_id):
    """Show a task and its history"""
    task_info = get_task_info(task_id)

    if task_info:
        print_task_info(task_info)
    else:
        print(f'Task with id {task_id} not found.')


@cli.command()
@click.pass_context
@click.argument(
    'task_id',
    type=str,
    callback=validate_taskid_callback)
@click.option(
    '-s',
    '--start',
    default='',
    show_default=True,
    type=str,
    callback=validate_time_callback,
    help='The optional time at which the work task has started')
@click.option(
    '-t',
    '--tag',
    multiple=True,
    default=[],
    show_default=True,
    help='Optional tags to be applied to the workday task')
@click.option(
    '-m',
    '--message',
    default='',
    show_default=True,
    type=str,
    help='The optional message to be associated with the workday task')
@click.option(
    '-e',
    '--end',
    default='',
    show_default=True,
    type=str,
    callback=validate_time_callback,
    help='The optional time at which the work task was finished')
@click.option(
    '-d',
    '--date',
    default='',
    show_default=True,
    callback=validate_date_callback,
    type=str,
    help='The date at which the task has happened')
def amend(ctx, task_id, start, end, tag, message, date):
    """Change an existing task"""
    try:
        amend_task(task_id, tags=list(tag), start=start, end=end, message=message, date=date)
    except ValueError as error:
        print_error(error)


@cli.command()
@click.pass_context
@click.option(
    '-d',
    '--date',
    default='',
    show_default=True,
    callback=validate_date_callback,
    type=str,
    help='The date for which the tasks should be exported')
@click.option(
    '-o',
    '--output',
    default='',
    show_default=True,
    type=str,
    help='The file path to where the export should be written')
@click.option(
    '--csv',
    default=False,
    show_default=True,
    type=bool,
    is_flag=True,
    help='Determines if the export should be formatted as csv')
@click.option(
    '--pipe',
    default=False,
    show_default=True,
    type=bool,
    is_flag=True,
    help='Determines that the content of the exported file should be outputted to stdout')
@click.option(
    '-r',
    '--raw',
    default=False,
    type=bool,
    is_flag=True,
    help='Determines if all existing tasks should be returned or only the latest version of each'
)
def export(ctx, date, output, csv, pipe, raw):
    """Export the tasks of a day as JSON or CSV"""
    selected_export_type = ExportType.JSON
    if csv:
        selected_export_type = ExportType.CSV

    result = ''

    try:
        result = export_tasks(date=date,
                              file_path=output,
                              export_to=selected_export_type,
                              export_all=raw)
    except WdcError as error:
        handle_error(error)

    if pipe:
        print(result)


@cli.group('settings', invoke_without_command=True)
@click.pass_context
def settings_group(ctx):
    """Show and change the settings"""
    if ctx.invoked_subcommand is None:
        tt.print(
            [[name, str(setting_value(name)), setting.description] for name, setting in SETTINGS.items()],
            header=['Name', 'Value', 'Description'],
            style=tt.styles.thin_thick
        )


@settings_group.command('set')
@click.argument('name')
@click.argument('value')
def settings_set(name, value):
    """Change a setting"""
    try:
        set_setting(name, value)
    except ValueError as error:
        print_error(error)


@settings_group.command('reset')
@click.argument('name')
def settings_reset(name):
    """Restore the default of a setting"""
    try:
        reset_setting(name)
    except ValueError as error:
        print_error(error)


if __name__ == '__main__':
    cli(obj={})
