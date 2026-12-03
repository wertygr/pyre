from core.core import (
    post,
    buffer,
    Data,
    pft,
)
from core.command import (
    require_args,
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
}, prefix=("_._", "buffer"))

@require_args(3)
def buffer_command(data: Data) -> None:
    _buffer_commands_map(data.argv[2], data,f"[shell_command::buffer_command]: unknown subcommand: {data.argv[2]}")