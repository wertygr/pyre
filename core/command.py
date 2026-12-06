from collections import deque
from collections.abc import Sequence
from typing import Callable
from functools import wraps
from pygments.lexers import PythonLexer
from .core import Data, post, buffer, pft
from typing import Any

type CommandFunc = Callable[[Data], Any]

def reverse_search_flag(modes: set[str], flags: list[str], def_mode: str)-> str:
    for i in reversed(flags):
        if i in modes:
            return i
    return def_mode

def flag_mapping(flag_map: dict[str, tuple[Callable, bool]], command_args: list[str], *args, **kwargs) -> None:
    args_set = set(command_args)
    deque(
        (action(*args, **kwargs) for flag, (action, run_if_present) in flag_map.items()
         if (flag in args_set) == run_if_present),
        maxlen=0
    )

def text_mapping(text: str, argv: list[str], data: Data):
    flag_mapping({
        "copy": (lambda: buffer(data, "write", text), True),
        "silent": (lambda: pft(text, data, end=""), False),
    }, argv)
def require_args(min_argc: int) -> Callable[[CommandFunc], CommandFunc]:
    def decorator(func: CommandFunc) -> CommandFunc:
        @wraps(func)
        def wrapper(data: Data) -> None:
            if data.argc < min_argc:
                post(f"[{func.__name__}]: not enough arguments(min argc: {min_argc})", data)
                return
            func(data)
        return wrapper
    return decorator

def set_key(data: Any, keys: list[Any], value: Any) -> None:
    for key in keys[:-1]:
        if key not in data:
            data[key] = {}
        data = data[key]

    data[keys[-1]] = value

def is_dict_at_path(data: Any, path: Sequence[Any]) -> bool:
    current = data
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return False
        current = current[key]
    return isinstance(current, dict)

completer_map = {}

def register_completer(c_map: dict[str, Any], prefix: tuple[str, ...]) -> None:
    set_key(completer_map, prefix, c_map)

class CommandMap:
    def __init__(
        self,
        command_map: dict[str, CommandFunc | tuple[CommandFunc, Any]],
        default_hook: CommandFunc | None = None,
        prefix: tuple[str, ...] | None = None,
    ) -> None:
        self.command_map: dict[str, CommandFunc] = {}
        self.default_hook = default_hook
        for key, value in command_map.items():
            if isinstance(value, tuple):
                func, comp = value
            else:
                func, comp = value, None
            self.command_map[key] = func
            if prefix is not None:
                if comp is None and is_dict_at_path(completer_map, (*prefix, key)):
                    continue
                register_completer(comp, (*prefix, key))
    def __call__(self, key: str, data: Data, error_message: str | None = None) -> None:
        func = self.command_map.get(key)
        if func:
            func(data)
            return
        if self.default_hook:
            self.default_hook(data)
            return
        if error_message:
            post(error_message, data)
