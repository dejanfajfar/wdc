from typing import Callable, Dict, Tuple

from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import HSplit
from prompt_toolkit.widgets import Button, Dialog, Label, RadioList, TextArea

from wdc.controller.settings import SETTINGS, get_setting, reset_setting, set_setting


def save_settings(old: Dict[str, str], new: Dict[str, str]) -> None:
    """Stores the changed values, an empty value restores the default. Nothing is stored if any value is invalid"""
    changed = {name: value.strip() for name, value in new.items() if value.strip() != old[name]}

    for name, value in changed.items():
        if value:
            SETTINGS[name].parse(value)

    for name, value in changed.items():
        if value:
            set_setting(name, value)
        else:
            reset_setting(name)


def settings_dialog(on_close: Callable[[bool], None]) -> Tuple[HSplit, TextArea]:
    """The settings dialog and its first field, on_close receives True if the values were saved"""
    old = {name: str(get_setting(name)) for name in SETTINGS}
    error = Label('')

    def read_value(field) -> str:
        return str(field.current_value) if isinstance(field, RadioList) else field.text

    def save(buffer=None):
        try:
            save_settings(old, {name: read_value(field) for name, field in fields.items()})
        except ValueError as invalid:
            error.text = str(invalid)
            return True

        on_close(True)
        return True

    def cancel(event=None):
        on_close(False)

    fields = {}
    for name, value in old.items():
        choices = SETTINGS[name].choices
        if choices:
            fields[name] = RadioList(values=[(choice, choice) for choice in choices], default=value)
        else:
            fields[name] = TextArea(text=value, multiline=False, width=8, accept_handler=save, style='class:text-area')

    rows = []
    for name, setting in SETTINGS.items():
        rows.append(Label(f'{name}: {setting.description}, default {setting.default}'))
        rows.append(fields[name])

    buttons = [Button('Save', handler=save), Button('Cancel', handler=cancel)]
    dialog = Dialog(
        title='Settings',
        body=HSplit(rows + [error, Label('Tab: next field, Enter: save, Esc: cancel. Empty restores the default.')]),
        buttons=buttons,
        modal=False
    )

    # An explicit order, focus_next only knows about windows which were already rendered
    order = [field.window for field in fields.values()] + [button.window for button in buttons]

    def move(event, step: int):
        current = event.app.layout.current_window
        event.app.layout.focus(order[(order.index(current) + step) % len(order)])

    bindings = KeyBindings()
    bindings.add('tab', eager=True)(lambda event: move(event, 1))
    bindings.add('s-tab', eager=True)(lambda event: move(event, -1))
    bindings.add('escape', eager=True)(cancel)
    bindings.add('c-c')(cancel)

    return HSplit([dialog], key_bindings=bindings, modal=True), next(iter(fields.values()))
