from prompt_toolkit.styles import Style

THEMES = {
    'default': Style.from_dict({
        'header': 'bg:#00252d #ffffff',
        'header.figure': '#89df95',
        'header.name': 'bold',
        'footer': 'reverse',
        'mode.working': 'bg:#89df95 #00252d bold',
        'mode.break': 'bg:#f0c674 #00252d bold',
        'mode.idle': 'bg:#555555 #ffffff bold',
        'title': 'bold #89df95',
        'progress.bar': '#89df95',
        'progress.track': '#444444',
        'countdown.box': 'bg:#00252d #ffffff',
        'countdown': 'bg:#00252d bold #f0c674',
        'countdown.over': 'bg:#00252d bold #ff6b6b',
        'line': '#666666',
        'selected': 'reverse'
    }),
    'light': Style.from_dict({
        'header': 'bg:#e6f4ea #00252d',
        'header.figure': '#137333 bold',
        'header.name': '#00252d bold',
        'footer': 'bg:#dadce0 #202124',
        'mode.working': 'bg:#137333 #ffffff bold',
        'mode.break': 'bg:#f9ab00 #202124 bold',
        'mode.idle': 'bg:#80868b #ffffff bold',
        'title': 'bold #137333',
        'progress.bar': '#137333',
        'progress.track': '#bdc1c6',
        'countdown.box': 'bg:#f1f3f4 #202124',
        'countdown': 'bg:#f1f3f4 bold #b06000',
        'countdown.over': 'bg:#f1f3f4 bold #c5221f',
        'line': '#bdc1c6',
        'selected': 'bg:#ceead6 #00252d'
    }),
    'mono': Style.from_dict({
        'header': 'reverse bold',
        'header.figure': 'bold',
        'header.name': 'bold',
        'footer': 'reverse',
        'mode.working': 'bold',
        'mode.break': 'bold underline',
        'mode.idle': 'noreverse',
        'title': 'bold',
        'progress.bar': 'bold',
        'progress.track': '',
        'countdown.box': '',
        'countdown': 'bold',
        'countdown.over': 'bold reverse',
        'line': '',
        'selected': 'reverse'
    })
}

THEME_NAMES = tuple(THEMES.keys())


def get_theme(name: str) -> Style:
    return THEMES.get(name, THEMES['default'])
