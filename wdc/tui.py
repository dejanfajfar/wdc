import contextlib
import io as streams
from typing import Callable, List

import click
from prompt_toolkit.application import Application
from prompt_toolkit.filters import Condition
from prompt_toolkit.formatted_text import ANSI, split_lines, to_formatted_text
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import (ConditionalContainer, DynamicContainer, Float, FloatContainer,
                                   FormattedTextControl, HSplit, Layout, VSplit, Window)
from prompt_toolkit.layout.menus import CompletionsMenu
from prompt_toolkit.layout.utils import explode_text_fragments
from prompt_toolkit.styles import DynamicStyle
from prompt_toolkit.widgets import Frame, TextArea

from wdc.classes import WdcTask
from wdc.controller.settings import get_setting
from wdc.controller.work_day import list_tasks
from wdc.helper import io
from wdc.interactive import Session, WdcCompleter, format_time, status_fragments
from wdc.settings_dialog import settings_dialog
from wdc.themes import get_theme
from wdc.time import today
from wdc.version import app_version

TASK_COLUMN_WIDTH = 52
MIN_TWO_COLUMN_WIDTH = 100

LOGO = [
    (' ●   ╱ ', '█   █ █▀▀▄ ▄▀▀▀'),
    ('╱▙▄▄╱  ', '█ █ █ █  █ █   '),
    ('▔▔▌    ', '▀▄▀▄▀ █▄▄▀ ▀▄▄▄')
]


def current_style():
    try:
        return get_theme(str(get_setting('theme')))
    except Exception:
        return get_theme('default')


class CaptureStream(streams.StringIO):
    def isatty(self):
        # Keeps the colours of the command output
        return True


def header_text():
    fragments = []
    for number, (figure, name) in enumerate(LOGO):
        fragments += [('class:header.figure', f' {figure}'), ('class:header.name', name)]
        if number == len(LOGO) - 1:
            fragments.append(('', f'   version {app_version()}'))
        fragments.append(('', '\n'))

    return fragments[:-1]


def tasks_text():
    try:
        tasks = list_tasks(today(), False)
    except Exception:
        return [('', ' Cannot read the tasks')]

    fragments = [('class:title', f' Today, {today()}\n\n')]

    if not tasks:
        return fragments + [('', ' No tasks booked')]

    row = ' {:<8}  {:<5}  {:<5}  {:<9.9}  {:.15}\n'
    fragments.append(('bold', row.format('Id', 'Start', 'End', 'Tags', 'Description')))

    for task in tasks:
        end = format_time(task.end) if task.end else ''
        fragments.append(('', row.format(task.id, format_time(task.start), end, task.tags, task.description)))

    return fragments


class Tui(object):
    def __init__(self, cli: click.Group):
        io.HOME_DIR_PATH.mkdir(parents=True, exist_ok=True)

        self.session = Session(cli, picker=self.open_picker, settings_editor=self.open_settings)
        self._lines = []
        self._scroll = 0
        self._dialog = None

        self.input = TextArea(
            multiline=False,
            prompt=lambda: self.session.prompt,
            history=FileHistory(str(io.HOME_DIR_PATH / 'history')),
            completer=WdcCompleter(cli),
            complete_while_typing=True
        )
        self._output = Window(FormattedTextControl(self._output_text))

        self.add_output('/help lists the commands, /exit leaves, PageUp/PageDown scroll.\n')

        self.app = Application(
            layout=Layout(self._layout(), focused_element=self.input),
            key_bindings=self._bindings(),
            style=DynamicStyle(current_style),
            full_screen=True,
            mouse_support=Condition(lambda: self._dialog is not None),
            refresh_interval=1
        )

    def _layout(self) -> FloatContainer:
        def line(**kwargs):
            return Window(style='class:line', **kwargs)

        two_columns = Condition(lambda: self.app.output.get_size().columns >= MIN_TWO_COLUMN_WIDTH)

        left = HSplit([self._output, line(height=1, char='─'), self.input])
        right = VSplit([
            line(width=1, char='│'),
            Window(FormattedTextControl(tasks_text), width=TASK_COLUMN_WIDTH)
        ])

        body = HSplit([
            Window(FormattedTextControl(header_text), height=len(LOGO), style='class:header'),
            line(height=1, char='─'),
            VSplit([left, ConditionalContainer(right, filter=two_columns)]),
            Window(FormattedTextControl(status_fragments), height=1, style='class:footer')
        ])

        dialog = ConditionalContainer(
            DynamicContainer(lambda: self._dialog or Window()),
            filter=Condition(lambda: self._dialog is not None)
        )

        return FloatContainer(body, floats=[
            Float(CompletionsMenu(max_height=10), xcursor=True, ycursor=True),
            Float(dialog)
        ])

    def _bindings(self) -> KeyBindings:
        bindings = KeyBindings()
        typing = Condition(lambda: self._dialog is None)

        @bindings.add('enter', filter=typing)
        def submit(event):
            self.submit()

        @bindings.add('c-c', filter=typing)
        def discard(event):
            self.input.buffer.reset()

        @bindings.add('c-d', filter=typing & Condition(lambda: not self.input.text))
        def leave(event):
            event.app.exit()

        @bindings.add('pageup', filter=typing)
        def scroll_up(event):
            self.scroll(10)

        @bindings.add('pagedown', filter=typing)
        def scroll_down(event):
            self.scroll(-10)

        return bindings

    def _output_size(self):
        info = self._output.render_info
        if info:
            return info.window_width, info.window_height

        return 80, 20

    def _wrapped_lines(self) -> List[list]:
        width = max(self._output_size()[0], 1)
        wrapped = []

        for line in self._lines:
            characters = explode_text_fragments(line)
            for start in range(0, max(len(characters), 1), width):
                wrapped.append(characters[start:start + width])

        return wrapped

    def _output_text(self):
        lines = self._wrapped_lines()
        height = self._output_size()[1]
        end = max(len(lines) - self._scroll, min(height, len(lines)))

        fragments = []
        for line in lines[max(end - height, 0):end]:
            fragments += line + [('', '\n')]

        return fragments[:-1]

    @property
    def output(self) -> str:
        return '\n'.join(''.join(fragment[1] for fragment in line) for line in self._lines)

    def scroll(self, lines: int) -> None:
        maximum = max(len(self._wrapped_lines()) - self._output_size()[1], 0)
        self._scroll = min(max(self._scroll + lines, 0), maximum)

    def add_output(self, text: str) -> None:
        if not text:
            return

        fragments = to_formatted_text(ANSI(text.rstrip('\n').expandtabs()))
        self._lines += list(split_lines(fragments))
        self._scroll = 0

    def capture(self, action: Callable[[], None]) -> None:
        stream = CaptureStream()

        with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
            action()

        self.add_output(stream.getvalue())

    def submit(self) -> None:
        line = self.input.text
        if not line.strip():
            return

        self.add_output(f'{self.session.prompt}{line}')
        self.input.buffer.append_to_history()
        self.input.buffer.reset()

        self.capture(lambda: self.session.handle(line))
        self._apply_prefill()

        if not self.session.running:
            self.app.exit()

    def _apply_prefill(self) -> None:
        if self.session.prefill:
            self.input.text, self.session.prefill = self.session.prefill, ''
            self.input.buffer.cursor_position = len(self.input.text)

    def _open_dialog(self, dialog: HSplit, focus) -> None:
        self._dialog = dialog
        self.app.layout.focus(focus)
        # Without this the dialog key bindings are only active after the next rendering
        self.app.layout.update_parents_relations()

    def _close_dialog(self) -> None:
        self._dialog = None
        self.app.layout.focus(self.input)

    def open_settings(self) -> None:
        def close(saved: bool):
            self._close_dialog()
            if saved:
                self.add_output('Settings saved')

        dialog, first_field = settings_dialog(close)
        self._open_dialog(dialog, first_field)

    def open_picker(self, tasks: List[WdcTask], done: Callable[[str], None]) -> None:
        selected = [0]
        bindings = KeyBindings()

        def options():
            fragments = []
            for number, task in enumerate(tasks):
                end = format_time(task.end) if task.end else '     '
                style = 'class:selected' if number == selected[0] else ''
                text = f' {format_time(task.start)}-{end}  {task.tags}  {task.description} \n'
                fragments.append((style, text))

            return fragments

        @bindings.add('up')
        def up(event):
            selected[0] = (selected[0] - 1) % len(tasks)

        @bindings.add('down')
        def down(event):
            selected[0] = (selected[0] + 1) % len(tasks)

        @bindings.add('enter')
        def accept(event):
            self._close_dialog()
            self.capture(lambda: self.session.safely(done, tasks[selected[0]].id))
            self._apply_prefill()

        @bindings.add('escape', eager=True)
        @bindings.add('c-c')
        def cancel(event):
            self._close_dialog()

        control = FormattedTextControl(options, focusable=True, key_bindings=bindings, show_cursor=False)
        frame = Frame(Window(control, style='class:dialog.body'), title='Select a task (Esc to cancel)')
        self._open_dialog(HSplit([frame], modal=True), control)


def run_session(cli: click.Group) -> None:
    Tui(cli).app.run()
