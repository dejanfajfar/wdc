import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from click.testing import CliRunner
from freezegun import freeze_time

from wdc.classes import WdcTask
from wdc.helper.io import write_task
from wdc.interactive import Session
from wdc.runner import cli


class StatisticsFixture(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())) / '.wdc'
        self.enterContext(patch('wdc.helper.io.HOME_DIR_PATH', self.home))
        self.runner = CliRunner()

    def report(self, *args):
        result = self.runner.invoke(cli, args)
        self.assertEqual(0, result.exit_code, result.output)
        return result.output

    @staticmethod
    def table_rows(output):
        return [[cell.strip() for cell in line.split('\u2502')[1:-1]]
                for line in output.splitlines() if line.startswith('\u2502')]

    def test_week_across_years_excludes_adjacent_days(self):
        write_task(WdcTask('a', '2020-12-27', '0800', '1200', '', ''))
        write_task(WdcTask('b', '2020-12-28', '0900', '1015', '', ''))
        write_task(WdcTask('c', '2021-01-03', '0845', '1000', '', ''))
        write_task(WdcTask('d', '2021-01-04', '0900', '1700', '', ''))

        output = self.report('statw', '2020-W53')
        self.assertIn('2020-12-28 to 2021-01-03', output)
        self.assertNotIn('2020-12-27', output)
        self.assertNotIn('2021-01-04', output)
        self.assertIn('Total work time: 02:30', output)

    def test_month_sums_work_and_each_tag_without_counting_gaps_or_breaks(self):
        write_task(WdcTask('a', '2024-02-29', '1300', '1445', 'dev', ''))
        write_task(WdcTask('b', '2024-02-29', '0850', '1005', 'dev,admin,dev,', ''))
        write_task(WdcTask('c', '2024-02-29', '1200', '1230', 'Break', ''))
        write_task(WdcTask('d', '2024-02-29', '1500', '', '', ''))
        write_task(WdcTask('e', '2024-03-01', '0800', '0900', 'other', ''))

        output = self.report('statm', '202402')
        rows = self.table_rows(output)
        self.assertIn(['2024-02-29', '08:50', '14:45', '03:00'], rows)
        self.assertIn(['Date', 'admin', 'dev'], rows)
        self.assertIn(['2024-02-29', '01:15', '03:00'], rows)
        self.assertIn('Total work time: 03:00', output)

    def test_tag_columns_align_across_days_and_skip_break_only_days(self):
        write_task(WdcTask('a', '2024-01-01', '0800', '0830', 'break', ''))
        write_task(WdcTask('b', '2024-01-02', '0900', '1015', 'review', ''))
        write_task(WdcTask('c', '2024-01-03', '1100', '1200', '', ''))
        write_task(WdcTask('d', '2024-01-04', '1400', '1430', 'dev', ''))

        output = self.report('statw', '2024-W01')
        self.assertIn('2024-01-02 to 2024-01-04', output)
        self.assertNotIn('2024-01-01', output)
        self.assertEqual([
            ['Date', 'dev', 'review'],
            ['2024-01-02', '', '01:15'],
            ['2024-01-03', '', ''],
            ['2024-01-04', '00:30', ''],
        ], self.table_rows(output)[-4:])

    def test_latest_version_wins_before_filtering_by_period(self):
        write_task(WdcTask('a', '2024-01-31', '0900', '1600', 'old', '', '9'))
        write_task(WdcTask('a', '2024-02-01', '0900', '1000', 'new', '', '10'))
        before = {path: path.read_bytes() for path in self.home.iterdir()}

        self.assertIn('No statistics', self.report('statm', '202401'))
        self.assertIn('Total work time: 01:00', self.report('statw', '2024-W05'))
        self.assertEqual(before, {path: path.read_bytes() for path in self.home.iterdir()})

    def test_untagged_open_task_has_no_end_or_tag_table(self):
        write_task(WdcTask('a', '2024-01-01', '0900', '', '', ''))
        output = self.report('statm', '202401')
        self.assertIn('Total work time: 00:00', output)
        self.assertNotIn('None', output)
        self.assertEqual(1, output.count('Date'))

    def test_defaults_follow_the_current_iso_week_and_calendar_month(self):
        write_task(WdcTask('a', '2020-12-31', '0800', '2200', '', ''))
        write_task(WdcTask('b', '2021-01-01', '0800', '2100', '', ''))
        with freeze_time('2021-01-01'):
            self.assertIn('Total work time: 27:00', self.report('statw'))
            self.assertIn('Total work time: 13:00', self.report('statm'))
        with freeze_time('2021-02-01'):
            self.assertIn('No statistics', self.report('statw'))
            self.assertIn('No statistics', self.report('statm'))

    def test_session_uses_selected_date_unless_period_is_given(self):
        write_task(WdcTask('a', '2020-12-31', '0800', '0900', '', ''))
        session = Session(cli, picker=None, settings_editor=None)
        with freeze_time('2022-01-01'), redirect_stdout(StringIO()) as output:
            session.handle('/date 2020-12-31')
            session.handle('/statw')
            session.handle('/statm')
            session.handle('/statm 202203')
        self.assertEqual(2, output.getvalue().count('Total work time: 01:00'))
        self.assertIn('No statistics', output.getvalue())

    def test_empty_period_does_not_create_the_data_directory(self):
        self.assertIn('No statistics', self.report('statw', '2024-W01'))
        self.assertFalse(self.home.exists())

    def test_invalid_period_is_a_usage_error(self):
        for command, values in [('statw', ['foo', '2021-W53', '2024-W1', '2024-W00', '2024-W01-1', '9999-W52']),
                                ('statm', ['20241', '202413', '202400', '202401x', '2024-01'])]:
            for value in values:
                with self.subTest(value=value):
                    result = self.runner.invoke(cli, [command, value])
                    self.assertEqual(2, result.exit_code)
                    self.assertIn('Invalid value', result.output)
