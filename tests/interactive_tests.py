import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from freezegun import freeze_time
from prompt_toolkit.application import create_app_session
from prompt_toolkit.completion import CompleteEvent
from prompt_toolkit.document import Document
from prompt_toolkit.input import DummyInput
from prompt_toolkit.output import DummyOutput

from wdc.controller.work_day import end_last_task, list_tasks, running_task, start_work_task
from wdc.interactive import Session, WdcCompleter, status_fragments, status_line
from wdc.runner import cli
from wdc.themes import get_theme
from wdc.tui import Tui, break_countdown_fragments, current_style, tasks_text


class TempHomeFixture(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name) / '.wdc'
        patcher = patch('wdc.helper.io.HOME_DIR_PATH', self.home)
        patcher.start()
        self.addCleanup(patcher.stop)


@freeze_time('2020-10-25 12:00')
class RunningTaskFixture(TempHomeFixture):
    def tasks(self):
        return {t.description: (t.start, t.end) for t in list_tasks('2020-10-25', False)}

    def test_start_ends_the_running_task(self):
        start_work_task('0800', '', [], 'first', '')
        start_work_task('0900', '', [], 'second', '')

        self.assertEqual({'first': ('0800', '0900'), 'second': ('0900', '')}, self.tasks())

    def test_earlier_start_keeps_the_running_task_open(self):
        start_work_task('0900', '', [], 'running', '')
        start_work_task('0700', '0800', [], 'earlier', '')

        self.assertEqual(('0900', ''), self.tasks()['running'])

    def test_end_closes_the_running_task_and_not_the_last_written(self):
        start_work_task('0900', '', [], 'running', '')
        start_work_task('0700', '0800', [], 'earlier', '')
        end_last_task('2020-10-25', '1000')

        self.assertEqual({'running': ('0900', '1000'), 'earlier': ('0700', '0800')}, self.tasks())

    def test_end_without_running_task_writes_nothing(self):
        self.assertIsNone(end_last_task('2020-10-25', '1000'))
        self.assertIsNone(running_task('2020-10-25'))


class SessionFixture(TempHomeFixture):
    def setUp(self):
        super().setUp()
        self.picked = None
        self.session = Session(cli, picker=lambda tasks, done: done(self.picked), settings_editor=lambda: None)

    def test_selected_date_is_the_default(self):
        self.session.handle('/date 2020-10-20')
        self.session.handle('/start 0800 -m "code review"')
        self.session.handle('/start 0900 -d 2020-10-21')

        self.assertEqual('wdc 2020-10-20> ', self.session.prompt)
        self.assertEqual('code review', list_tasks('2020-10-20', False)[0].description)
        self.assertEqual(1, len(list_tasks('2020-10-21', False)))

    def test_invalid_date_keeps_the_selection(self):
        self.session.handle('/date 2020-02-31')

        self.assertIsNone(self.session.date)

    def test_errors_do_not_end_the_session(self):
        for line in ['/calc', '/start 0800 -m "open', '/calc 99', '/nope', '/info x', 'hello']:
            self.session.handle(line)

        self.assertTrue(self.session.running)

    @freeze_time('2020-10-25 09:15')
    def test_start_without_time_uses_current_time(self):
        self.session.handle('/start')
        task = list_tasks('2020-10-25', False)[0]

        self.assertEqual(('0915', ''), (task.start, task.end))

    @freeze_time('2020-10-25 10:30')
    def test_start_with_options_only_uses_current_time(self):
        self.session.handle('/start -t dev -m "quick task"')
        task = list_tasks('2020-10-25', False)[0]

        self.assertEqual(('1030', 'dev', 'quick task'), (task.start, task.tags, task.description))

    @freeze_time('2020-10-25 12:45')
    def test_end_without_time_uses_current_time(self):
        self.session.handle('/start 0900')
        self.session.handle('/end')
        task = list_tasks('2020-10-25', False)[0]

        self.assertEqual(('0900', '1245'), (task.start, task.end))

    def test_exit(self):
        self.session.handle('/exit')

        self.assertFalse(self.session.running)

    @freeze_time('2020-10-25 12:00')
    def test_amend_uses_the_picker(self):
        self.session.handle('/start 0800')
        self.picked = list_tasks('2020-10-25', False)[0].id

        self.session.handle('/amend')
        self.assertEqual(f'/amend {self.picked} ', self.session.prefill)

        self.session.handle('/amend -m changed')
        self.assertEqual('changed', list_tasks('2020-10-25', False)[0].description)

    @freeze_time('2020-10-25 12:00')
    def test_status_line(self):
        self.assertEqual(' [Idle] No tasks today', status_line())

        self.session.handle('/start 0800 -t dev -m review')

        self.assertEqual(' [Working] 04:00 [dev] review | Remaining 03:45', status_line())

        self.session.handle('/end -e 1000')

        self.assertEqual(' [Idle] | Remaining 05:45', status_line())

    def test_status_line_remaining_countdown(self):
        self.session.handle('/settings set work_time 0800')

        with freeze_time('2020-10-25 12:30'):
            self.session.handle('/start 0800 -e 1000')
            self.session.handle('/start 1030 -e 1230')
            self.assertEqual(' [Idle] | Remaining 04:00', status_line())

        with freeze_time('2020-10-25 16:30'):
            self.session.handle('/start 1230 -e 1630')
            self.assertEqual(' [Idle] | Done', status_line())

        with freeze_time('2020-10-25 16:45'):
            self.session.handle('/start 1630 -e 1645')
            self.assertEqual(' [Idle] | Overtime 00:15', status_line())

    @freeze_time('2020-10-25 12:00')
    def test_status_line_mode_styles(self):
        self.assertEqual('class:mode.idle', status_fragments()[0][0])

        self.session.handle('/start 0800')
        self.assertEqual('class:mode.working', status_fragments()[0][0])

        self.session.handle('/pause 1000')
        self.assertEqual('class:mode.break', status_fragments()[0][0])

        self.session.handle('/end -e 1030')
        self.assertEqual('class:mode.idle', status_fragments()[0][0])

    def test_pause_lifecycle_and_remaining_time(self):
        with freeze_time('2020-10-25 10:00'):
            self.session.handle('/start 0800 -m work')
            self.assertEqual(' [Working] 02:00 work | Remaining 05:45', status_line())

            self.session.handle('/pause')
            self.assertEqual(' [Break] 00:00:00 | Remaining 05:45', status_line())

        # During break, remaining time stays paused at 05:45
        with freeze_time('2020-10-25 10:30'):
            self.assertEqual(' [Break] 00:30 | Remaining 05:45', status_line())

            # Starting a new task ends the break and returns to Working
            self.session.handle('/start -m resume')
            self.assertEqual(' [Working] 00:00:00 resume | Remaining 05:45', status_line())

        # Pausing again and calling /end puts the app into Idle
        with freeze_time('2020-10-25 11:00'):
            self.session.handle('/pause')
            self.session.handle('/pause')  # already on break
            self.assertEqual(' [Break] 00:00:00 | Remaining 05:15', status_line())

            self.session.handle('/end')
            self.assertEqual(' [Idle] | Remaining 05:15', status_line())

        tasks = {(t.start, t.end, t.tags) for t in list_tasks('2020-10-25', False)}
        self.assertEqual({
            ('0800', '1000', ''),
            ('1000', '1030', 'break'),
            ('1030', '1100', ''),
            ('1100', '1100', 'break')
        }, tasks)

    def test_status_line_elapsed_precision(self):
        with freeze_time('2020-10-25 12:00:00'):
            self.session.handle('/start 1200')

        with freeze_time('2020-10-25 12:05:32'):
            self.assertIn(' 00:05:32 |', status_line())

        with freeze_time('2020-10-25 12:14:59'):
            self.assertIn(' 00:14:59 |', status_line())

        with freeze_time('2020-10-25 12:15:00'):
            self.assertIn(' 00:15 |', status_line())

        with freeze_time('2020-10-25 11:30:00'):
            self.assertIn(' 00:00:00 |', status_line())

    def test_settings_completion(self):
        completer = WdcCompleter(cli)

        def complete(text):
            return [c.text for c in completer.get_completions(Document(text), CompleteEvent())]

        self.assertEqual(['set', 'reset'], complete('/settings '))
        self.assertEqual(['work_time'], complete('/settings set w'))

    @freeze_time('2020-10-25 12:00')
    def test_status_line_uses_the_settings(self):
        self.session.handle('/settings set work_time 0800')
        self.session.handle('/settings set break_duration 0')
        self.session.handle('/start 0800')

        self.assertTrue(status_line().endswith('Remaining 04:00'))

    def test_completion(self):
        self.session.handle('/start 0800 -t dev')
        completer = WdcCompleter(cli)

        def complete(text):
            return [c.text for c in completer.get_completions(Document(text), CompleteEvent())]

        self.assertEqual([], complete(''))
        self.assertEqual(['/start', '/statm', '/statw'], complete('/st'))
        self.assertEqual(['dev'], complete('/start 0900 -t '))
        self.assertIn('--message', complete('/start 0900 --m'))
        self.assertEqual(1, len(complete('/info ')))


class TuiFixture(TempHomeFixture):
    def setUp(self):
        super().setUp()
        session = create_app_session(input=DummyInput(), output=DummyOutput())
        session.__enter__()
        self.addCleanup(session.__exit__, None, None, None)
        self.tui = Tui(cli)

    def enter(self, line):
        self.tui.input.text = line
        self.tui.submit()

    def test_dynamic_theme_follows_setting(self):
        self.assertIs(get_theme('default'), current_style())

        self.enter('/settings set theme light')
        self.assertIs(get_theme('light'), current_style())

        self.enter('/settings set theme mono')
        self.assertIs(get_theme('mono'), current_style())

    def test_command_output_is_shown(self):
        self.enter('/calc 0800')
        self.enter('/nope')

        self.assertIn('wdc> /calc 0800\n1615', self.tui.output)
        self.assertIn('Unknown command /nope', self.tui.output)

    @freeze_time('2020-10-25 12:00')
    def test_today_column(self):
        self.enter('/settings set work_time 0800')
        self.enter('/start 0800 -t dev -m review')
        self.enter('/pause 1000')
        rendered = ''.join(f[1] for f in tasks_text())

        self.assertIn('25%', rendered)
        self.assertIn('█', rendered)
        self.assertIn('░', rendered)
        self.assertIn('Start  Tags          Message', rendered)
        self.assertIn('08:00  dev           review', rendered)
        self.assertIn('10:00  BREAK         ', rendered)
        self.assertNotIn('Id', rendered)

    @freeze_time('2020-10-25 12:00')
    def test_amend_prefills_the_input(self):
        self.enter('/start 0800')
        task_id = list_tasks('2020-10-25', False)[0].id

        self.tui.session._run_picked('amend', [], task_id)
        self.tui._apply_prefill()

        self.assertEqual(f'/amend {task_id} ', self.tui.input.text)

    def test_break_countdown_overlay(self):
        self.enter('/settings set break_duration 30')

        with freeze_time('2020-10-25 10:00:00'):
            self.assertEqual([], break_countdown_fragments())
            self.enter('/pause')
            fragments = break_countdown_fragments()
            self.assertEqual('class:countdown', fragments[0][0])
            self.assertIn('Break remaining', fragments[1][1])

        with freeze_time('2020-10-25 10:35:10'):
            fragments = break_countdown_fragments()
            self.assertEqual('class:countdown.over', fragments[0][0])
            self.assertIn('Break overdue', fragments[1][1])

            self.enter('/end')
            self.assertEqual([], break_countdown_fragments())

        with freeze_time('2020-10-25 11:00:00'):
            self.enter('/pause')
            self.assertNotEqual([], break_countdown_fragments())
            self.enter('/start -m back')
            self.assertEqual([], break_countdown_fragments())


if __name__ == '__main__':
    unittest.main()
