import threading
from asyncio import AbstractEventLoop, Task, futures
from typing import Any

from plugins.plugin_tools import PluginData
from plugins.plugin_tools.plugin_types import (PluginApi)

from prompt_toolkit.styles import BaseStyle
from pygments.lexers import PythonLexer
from pygments.lexer import RegexLexer

from pyre_const import SETTINGS_FILE

class PromptObject:
    def __init__(self) -> None:
        self.notifications: list[str] = []

class AsyncState:
    def __init__(self) -> None:
        self.future: dict[str, Any] = {}
        self.task: dict[str, Task] = {}
        self.started: dict[str, float] = {}
        self.beat: float = 0.0
        self.loop: None|AbstractEventLoop = None
        self.thread: threading.Thread | None = None
        self.plugin: dict[str, futures.Future] = {}

class Data(PluginData):
    def __init__(self) -> None:
        self.last_error: str = ""
        self.repl_mode: dict = {}
        self._repl_cache_id: int = 0
        self.settings: dict = {}
        self.settings_file: str = SETTINGS_FILE
        self.pt_style: BaseStyle
        self.script_dir: str = ""
        self.api: PluginApi = {} # type: ignore
        self.plugin_space: dict = {}
        self._local_repl_mode:dict = {}
        self._pyt_plus_old_text: str = ""
        self.command: str = ""
        self.postfix: str = ""
        self.argc: int = 0
        self.argv: list[str] = []
        self.lexer: type[RegexLexer] = PythonLexer
        self.lexer_instance: RegexLexer = self.lexer()
        self.plugin_list: set[str] = set()
        self._buffer: str = ""
        self.async_state: AsyncState = AsyncState()
        self.command_completer = None
        self.prompt = PromptObject()