import os
import sys
import linecache
from collections import deque
from functools import partial

from plugin_tools import PluginData
from .shell_cmd.async_cmd import _async_command
from .completer_utils import (
    text_mapping_complete,
    linecache_complete,
    plugin_list_complete,
    plugin_load_complete
)

from pyre_commands import PathCompleterType
from pyre_plug_load import unload_plugin, load_plugin

from pyre_core import (
    post,
    buffer,
    Data,
    pft,
    require_args,
    text_mapping,
    CommandMap
)

_write_modes = (lambda mode, data:
    post(f"[shell_command::buffer_command[{mode}]]: not enough arguments", data) if data.argc < 4 else
    buffer(data, mode, data.argv[3])
)

_buffer_commands_map = CommandMap({
    "read": lambda data: pft(buffer(data, "read"), data, end=""),
    "write": lambda data: _write_modes("write", data),
    "write_add": lambda data: _write_modes("write_add",data),
    "clean": lambda data: buffer(data,"write", "")
})

@require_args(3)
def _buffer_command(data: Data) -> None:
    _buffer_commands_map(data.argv[2], data,f"[shell_command::buffer_command]: unknown subcommand: {data.argv[2]}")
@require_args(3)
def _read_vf(data: Data) -> None:
    if not(data.argv[2] in linecache.cache):
        e = f"[shell_command::read_vf]: not virtual file: {data.argv[2]}"
        post(e, data)
        return
    text = "".join(linecache.getlines(data.argv[2]))
    text_mapping(text, data.argv[2:], data)
@require_args(3)
def _del_vf(data: Data) -> None:
    for i in data.argv[2:]:
        if not(i in linecache.cache):
            e = f"[shell_command::del_vf]: not virtual file: \"{i}\""
            post(e, data)
            continue
        del linecache.cache[i]
@require_args(4)
def _hook_run(data: Data) -> None:
    hooks_dispatch = data.api["hook_dispatch"]
    hook_name = data.argv[2]
    try:
        # _._ hook_run "name" "{\"test\": \"test hook run\"}"
        hook_arg = eval(data.argv[3], data.repl_mode)
    except Exception as e:
        post(e, data)
        return
    hooks_dispatch(data, hook_name, hook_arg)
def _critical_error(_):
    raise RuntimeError("critical error in core(tester except)")
@require_args(3)
def _run_script(data: Data) -> None:
    path = data.argv[2]
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                data.command = line
                data.api["pars_command"](data)
    except Exception as e:
        post(e, data)


shell_commands_map = CommandMap({
    "clear": lambda _: os.system("cls") if os.name == "nt" else print("\033c", end=""),
    "exit": lambda _: sys.exit(0),
    "settings_reload": (
        lambda data: data.api["settings_load"](data, data.settings_file if data.argc < 3 else data.argv[2]),
        PathCompleterType(),
    ),
    "run": (_run_script, PathCompleterType()),
    "read_vf": (_read_vf, linecache_complete),
    "del_vf": (_del_vf, linecache_complete),
    "unload_plug": (
        lambda data: deque(map(partial(unload_plugin, data=data), data.argv[2:]), maxlen=0),
        plugin_load_complete
    ),
    "critical_error": _critical_error,
    "hook_run": _hook_run,
    "load_plug": (
        lambda data: deque(map(partial(load_plugin, data), data.argv[2:]), maxlen=0),
        plugin_list_complete
    ),
    "buffer": _buffer_command,
    "ls_vf": (
        lambda data: text_mapping("\n".join(f"{i} - {sum(len(line) for line in linecache.getlines(i))} char" for i in linecache.cache), data.argv[2:], data),
        text_mapping_complete
    ),
    "ls_plug": (
        lambda data: text_mapping("\n".join(data.plugin_list), data.argv[2:], data),
        text_mapping_complete
    ),
    "async": _async_command
}, prefix=("_._", ))

@require_args(2)
def shell_command(data: Data) -> None:
    shell_commands_map(data.argv[1], data,f"[shell_command]: unknown command: {data.argv[1]}")