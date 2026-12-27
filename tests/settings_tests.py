import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from click.testing import CliRunner
from prompt_toolkit.application import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

from wdc.controller.settings import get_setting, reset_setting, set_setting
from wdc.runner import cli
from wdc.tui import Tui


class SettingsFixture(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name) / '.wdc'
        patcher = patch('wdc.helper.io.HOME_DIR_PATH', self.home)
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_cli(self, *args):
        return CliRunner().invoke(cli, list(args), obj={}).output

    def test_defaults_without_file(self):
        self.assertEqual('0745', get_setting('work_time'))
        self.assertEqual(30, get_setting('break_duration'))
        self.assertEqual('default', get_setting('theme'))
        self.assertIn('0745', self.run_cli('settings'))

    def test_set_and_reset(self):
        set_setting('work_time', '0800')
        set_setting('break_duration', '0')
        set_setting('theme', 'LIGHT')
        self.assertEqual(('0800', 0, 'light'),
                         (get_setting('work_time'), get_setting('break_duration'), get_setting('theme')))

        reset_setting('work_time')
        reset_setting('theme')
        self.assertEqual(('0745', 0, 'default'),
                         (get_setting('work_time'), get_setting('break_duration'), get_setting('theme')))

    def test_calc_uses_settings_and_options_win(self):
        self.run_cli('settings', 'set', 'work_time', '0800')
        self.run_cli('settings', 'set', 'break_duration', '60')

        self.assertEqual('1700\n', self.run_cli('calc', '0800'))
        self.assertEqual('1600\n', self.run_cli('calc', '0800', '-b', '0'))
        self.assertEqual('1500\n', self.run_cli('calc', '0800', '-d', '0600'))

    def test_invalid_input_stores_nothing(self):
        for name, value in [('work_time', '800'), ('work_time', '0800x'),
                            ('break_duration', '-1'), ('theme', 'neon'), ('nope', '1')]:
            self.assertRaises(ValueError, set_setting, name, value)

        self.assertFalse((self.home / 'settings.toml').exists())

    def type_into_dialog(self, keys):
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            tui = Tui(cli)
            saved = []
            add_output = tui.add_output
            tui.add_output = lambda text: (saved.append(text), add_output(text))
            pipe.send_text('/settings\r' + keys + '\x04')
            tui.app.run()
            return 'Settings saved' in saved

    def test_dialog_saves_changes(self):
        clear = '\x05\x15'

        self.assertTrue(self.type_into_dialog(f'{clear}0800\t{clear}45\r'))
        self.assertEqual(('0800', 45), (get_setting('work_time'), get_setting('break_duration')))

        self.assertTrue(self.type_into_dialog(f'{clear}\r'))
        self.assertEqual(('0745', 45), (get_setting('work_time'), get_setting('break_duration')))

    def test_dialog_selects_theme(self):
        # Tab to break_duration, Tab to theme radio list, Down to light, Enter to select, Tab to Save, Enter to save
        self.assertTrue(self.type_into_dialog('\t\t\x1b[B\r\t\r'))
        self.assertEqual('light', get_setting('theme'))

    def test_dialog_cancel_and_invalid_value_store_nothing(self):
        self.assertFalse(self.type_into_dialog('\x05\x150800\x03'))
        self.assertFalse(self.type_into_dialog('\x05\x150800\t\x05\x15x\r\x03'))

        self.assertFalse((self.home / 'settings.toml').exists())

    def test_damaged_file(self):
        self.home.mkdir()
        (self.home / 'settings.toml').write_text('work_time =')

        self.assertRaisesRegex(ValueError, 'damaged', get_setting, 'work_time')


if __name__ == '__main__':
    unittest.main()
