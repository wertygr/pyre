from plugins.plugin_tools.plugin_types import Settings

SETTINGS_FILE = ".pyre_settings.json"
FILE_HISTORY = ".py_history"

PYT_SAVE = "pyt_save"
PYT_CACHE = ".pyt_save"

STOP_TIMEOUT = 5
BEAT_INTERVAL = 0.1
STUCK_AFTER = 3.0

DEFAULT_SETTINGS: Settings = {
    "color": {},
    "style": {},
    "plugin": {},
    "alias_dict": {},
    "posix": False,
    "shlex": False,
    "shell": False,
    "vi_mode": False,
    "multiline": False,
    "separator": False,
    "completer": False,
    "alias_locals": False,
    "notifications": False,
    "mouse_support": False,
    "alias_globals": False,
    "bottom_toolbar": False,
    "shell_container": False,
    "repl_mode": "locals",
}