from pyre_const import STUCK_AFTER
from core.core import Data, post
from core.command import require_args, text_mapping, CommandMap
from pyre_plug_load import load_module
from pyre_async import async_status, async_run, async_del, async_start, async_stop

from prompt_toolkit_integration.completer.commands.completer_utils import plugin_list_complete, async_plugin_load
from prompt_toolkit_integration.notifications import add_notification
@require_args(4)
def _async_run(data: Data) -> None:
    plugin_name = data.argv[3]
    settings = data.settings["plugin"].get(plugin_name)
    if not settings:
        post(f"[shell_command::async_run]: plugin: {plugin_name} does not exist", data)
        return
    if plugin_name in data.async_state.plugin:
        post(f"[shell_command::async_run]: plugin {plugin_name} is already running", data)
        return
    try:
        module = data.repl_mode.get(plugin_name)
        if module is None:
            module = load_module(data, plugin_name)
        if module is None:
            post(f"[shell_command::async_run]: failed to load module: {plugin_name}", data)
            return
        async_run(data, plugin_name, module)
    except Exception as e:
        post(e, data)
def _async_del(data: Data) -> None:
    for i in data.argv[3:]:
        if i not in data.async_state.plugin:
            post(f"[shell_command::async_del]: plugin {i} is not running in async mode", data)
            continue
        async_del(data, i)
def _async_ls(data: Data) -> None:
    status = async_status(data)
    if not status["thread"]:
        thread = "stopped"
    elif status["stuck"] > STUCK_AFTER:
        thread = f"stuck({status['stuck']:.1f}s, in: {', '.join(status['plugin']) or '-'})"
    else:
        thread = "running"
    rows = [f"thread: {thread}"]
    rows.extend(f"{i} - async, queue: {status['queue'].get(i, '-')}" for i in status["plugin"])
    text_mapping("\n".join(rows), data.argv[3:], data)

_async_commands_map = CommandMap({
    "start": async_start,
    "stop": async_stop,
    "ls": _async_ls,
    "run": (_async_run, lambda state: plugin_list_complete(state) if async_status(state.data)["thread"] else add_notification(state.data, "async thread is not running(use: '. async start')")),
    "del": (_async_del, async_plugin_load),
}, prefix=(".", "async"))

@require_args(3)
def async_command(data: Data) -> None:
    command = data.argv[2]
    _async_commands_map(command, data,f"[shell_command::_async_command]: unknown command: {command}")