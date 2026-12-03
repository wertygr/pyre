import sys
import traceback
import linecache

from typing import Any, Callable, TextIO, Literal
from types import TracebackType

from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import PygmentsTokens
from pygments.lexers import PythonLexer

from .data import Data

NOP = lambda *_, **__: None
type CommandFunc = Callable[[Data], Any]


def pft(text: Any, data: Data, end: str = "\n", use_hook: bool = True, file: TextIO = sys.stdout) -> None:
    lexer = data.lexer_instance
    tokens = list(lexer.get_tokens(str(text)))
    print_formatted_text(
        PygmentsTokens(
            tokens
        ),
        style=getattr(data, "pt_style", None),
        end=end,
        include_default_pygments_style=False,
        file=file,
    )
    if use_hook:
        hooks_dispatch = data.api.get("hook_dispatch", NOP)
        hooks_dispatch(data, "pft", {"text": f"{text}"})


def buffer(data: Data, mode: Literal["read", "write", "write_add"], text: str = "",
           use_hook: bool = True) -> str | None:
    data.api["hook_dispatch"](data, "buffer", {"text": text, "mode": mode}) if use_hook else None
    if mode == "read":
        return data._buffer
    elif mode == "write":
        data._buffer = text
    elif mode == "write_add":
        data._buffer += text


def traceback_format(e: TracebackType | BaseException | str) -> str:
    if isinstance(e, TracebackType):
        e = "".join(traceback.format_tb(e))
    elif isinstance(e, BaseException):
        e = "".join(traceback.format_exception(type(e), e, e.__traceback__))
    return e


def post(e: TracebackType | BaseException | str, data: Data, use_hook: bool = True) -> None:
    is_recursion = isinstance(e, RecursionError)
    old_limit = sys.getrecursionlimit()

    if is_recursion:
        sys.setrecursionlimit(old_limit + 100)
        use_hook = False
    try:
        formatted_err = traceback_format(e)
        data.last_error = formatted_err

        if use_hook:
            hooks_dispatch = data.api.get("hook_dispatch", NOP)
            hooks_dispatch(data, "post", {"err": str(formatted_err)})

        pft(formatted_err, data, use_hook=use_hook)
    finally:
        if is_recursion:
            try:
                sys.setrecursionlimit(old_limit)
            except RecursionError:
                pass


def command_separators(command_arg: list[str], token: str = "_&_") -> list[list[str]]:
    subarrays = []
    current = []
    for item in command_arg:
        if item == token:
            if current:
                subarrays.append(current)
                current = []
        else:
            current.append(item)

    if current:
        subarrays.append(current)
    return subarrays


def str_is_int(string: str) -> bool:
    if not string:
        return False
    if string[0] in ["+", "-"]:
        return string[1:].isdigit()
    return string.isdigit()


def register_repl_source(source: str, data: Data) -> str:
    data._repl_cache_id += 1
    filename = f"<py_repl_{data._repl_cache_id}>"
    linecache.cache[filename] = (len(source), None, source.splitlines(keepends=True), filename)
    return filename
