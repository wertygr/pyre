import os
import json

from prompt_toolkit_integration.line_num import line_num
from prompt_toolkit_integration.bottom_toolbar import bottom_toolbar
from prompt_toolkit_integration.prompt import prompt as repl_prompt
from prompt_toolkit_integration.completer.commands.completer import CommandCompletion
from core.core import (
    NOP,
    pft,
    post,
    register_repl_source,
    buffer,
    Data,
    traceback_format,
)
from core.command import (
    flag_mapping,
    reverse_search_flag,
    require_args,
    CommandMap
)
from commands.shell_commands import shell_command
from commands.source_code import source_code
from prompt_toolkit_integration.completer.commands.completer_utils import text_mapping_complete, dynamics_completer
from commands.pyt import (
    pyt,
    pyt_pp,
    pyt_eval,
    pyt_exec,
)
from commands.sh import sh
from pyre_pars_command import pars_command, alias_parser
from pyre_plug_load import (
    load_plugin,
    hooks_dispatch
)
from pyre_async import async_post
from pyre_const import (
    DEFAULT_SETTINGS,
    FILE_HISTORY,
    SETTINGS_FILE,
)
from prompt_toolkit_integration.bindings import bindings
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style, merge_styles
from prompt_toolkit_integration.completer.commands.completer_type import PositionCompleterType, SliceCompleterType
#_________________________________________________________________________________________________

from prompt_toolkit.history import FileHistory
from pygments.token import string_to_tokentype
from prompt_toolkit.lexers import PygmentsLexer
from prompt_toolkit.styles import style_from_pygments_dict

#_________________________________________________________________________________________________

def search_plugin(data: Data) -> None:
    if data.argv[0] in data.settings["plugin"]:
        load_plugin(data, data.argv[0])
        return
    e = f"[search_plugin]: unknown command: {data.argv[0]}"
    post(e, data)

dispatcher_commands = CommandMap({
    "_pyt-eval_": (pyt_eval, lambda state: dynamics_completer(state.data)),
    "_pyt-exec_": pyt_exec,
    "_pyt++_": (
        pyt_pp,
        ("old", "save", "copy", "paste", "not_exec", "not_cache", "eval", "exec")
    ),
    "_pyt_": pyt,
    ".": shell_command,
    "sh": sh,
    "?": (
        source_code,
        (
            lambda state: PositionCompleterType({1}, state.data.repl_mode.keys()),
            PositionCompleterType({2}, ("code", "dis", "ast", "info", "closure", "signature")),
            PositionCompleterType(SliceCompleterType(3), text_mapping_complete),
        )
    ),
    "&&": NOP,
    "#": NOP,
}, default_hook=search_plugin, prefix=())

def dispatcher(data: Data) -> None:
    data.postfix = " ".join(data.argv[1:])
    data.argc = len(data.argv)
    dispatcher_commands(data.argv[0], data)

def settings_load(data: Data, file: str = SETTINGS_FILE) -> None:
    data.settings_file = os.path.abspath(file)
    try:
        with open(file, encoding="utf-8") as f:
            settings = json.load(f)
    except Exception as e:
        post(e, data)
        settings = {}
    settings = {
        **DEFAULT_SETTINGS,
        **settings,
    }
    if settings["repl_mode"] == "globals":
        data.repl_mode = globals()
        data.repl_mode["data"] = data
    else:
        data.repl_mode = data._local_repl_mode

    data.settings = settings

    try:
        pygments_style = style_from_pygments_dict({
            string_to_tokentype(key): value
            for key, value in settings["color"].items()
        })
        pt_style = Style.from_dict(settings["style"])
    except (ValueError, AttributeError) as e:
        pygments_style = Style([])
        pt_style = Style([])
        post(e, data)
    data.pt_style = merge_styles([pygments_style, pt_style])

def initialisation() -> Data:
    data = Data()
    data.script_dir = os.path.dirname(os.path.abspath(__file__))
    settings_load(data)
    # noinspection PyTypeChecker
    data.api = {
        "settings_load": settings_load,
        "post": post,
        "pft": pft,
        "pars_command": pars_command,
        "dispatcher": dispatcher,
        "buffer": buffer,
        "alias_parser": alias_parser,
        "data": data,
        "register_repl_source": register_repl_source,
        "hook_dispatch": hooks_dispatch,
        "traceback_format": traceback_format,
        "flag_mapping": flag_mapping,
        "reverse_search_flag": reverse_search_flag,
        "NOP": NOP,
        "require_args": require_args,
        "async_post": async_post,
    }
    data.command_completer = CommandCompletion(data)
    hooks_dispatch(data, "init", {"data": data})
    return data

#_________________________________________________________________________________________________

def repl_cycle(data: Data) -> None:
    toolbar = lambda: bottom_toolbar(data)
    prompt = lambda: repl_prompt(data)
    session = PromptSession(
        history=FileHistory(FILE_HISTORY),
        include_default_pygments_style=False,
        key_bindings=bindings,
    )
    session.app.data = data
    session.app.mode = "repl_cycle"
    while True:
        try:
            data.command = session.prompt(
                prompt,
                completer=data.command_completer if data.settings["completer"] else None,
                multiline=data.settings["multiline"],
                lexer=PygmentsLexer(data.lexer),
                style=data.pt_style,
                prompt_continuation=line_num,
                vi_mode=data.settings["vi_mode"],
                mouse_support=data.settings["mouse_support"],
                bottom_toolbar=toolbar if data.settings["bottom_toolbar"] else None,
            )
            for i in pars_command(data):
                data.argv = i.command
                dispatcher(data)
        except (EOFError, KeyboardInterrupt):
            pass
        except Exception as e:
            post(e, data)
            return

if __name__ == "__main__":
    repl_cycle(initialisation())