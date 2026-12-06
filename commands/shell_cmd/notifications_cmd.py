from core.command import CommandMap, require_args
from core.data import Data
from core.core import str_is_int, post
from core.command import text_mapping
from prompt_toolkit_integration.completer.commands.completer_utils import text_mapping_complete

def del_notification(data: Data) -> None:
    if "<all>" in data.argv:
        data.prompt.notifications.clear()
        return

    n = len(data.prompt.notifications)
    to_delete = set()

    for i in data.argv[3:]:
        if not str_is_int(i):
            post(f"[del_notification]: '{i}' not integer", data)
            continue

        idx = int(i)
        if not (-n <= idx < n):
            post(f"[del_notification]: '{i}' out of range", data)
            continue

        to_delete.add(idx % n)

    for idx in sorted(to_delete, reverse=True):
        del data.prompt.notifications[idx]

def add_notification(data: Data) -> None:
    if not data.settings["notifications"]:
        post("[add_notification]: notifications are not enabled", data)
        return
    for i in data.argv[3:]:
        data.prompt.notifications.append(i)


def read_notification(data: Data) -> None:
    if "<all>" in data.argv:
        text_mapping("".join(data.prompt.notifications), data.argv[3:], data)
        return
    txt = []
    n = len(data.prompt.notifications)
    for i in data.argv[3:]:
        if not str_is_int(i):
            post(f"[read_notification]: '{i}' not integer", data)
            continue
        idx = int(i)
        if not (-n <= idx < n):
            post(f"[del_notification]: '{i}' out of range", data)
            continue
        txt.append(data.prompt.notifications[idx])
    text_mapping("\n".join(txt), data.argv[3:], data)
notification_completer = lambda state: (n := state.data.prompt.notifications, ["<all>", *(str(i) for i in range(-len(n), len(n)))])[1] or None

cmd_map = CommandMap(
    {
        "del": (
            del_notification,
            notification_completer
        ),
        "ls": (
            lambda data: text_mapping("\n".join(f"[{i}]: {it if 'read' in data.argv else ''}" for i, it in enumerate(data.prompt.notifications)), data.argv[3:], data),
            ("read", *text_mapping_complete)
        ),
        "read": (
            read_notification,
            notification_completer
        ),
        "add": add_notification
    },
    prefix=(".", "notifications")
)

@require_args(3)
def notifications_cmd(data: Data) -> None:
    cmd_map(data.argv[2], data, f"[shell_command::_async_command]: unknown command: {data.argv[2]}")