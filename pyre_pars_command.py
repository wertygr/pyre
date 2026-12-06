import re
import shlex

from core.core import Data, post

from core.core import str_is_int
from prompt_toolkit_integration.notifications import add_notification

def _alias_position_validate(alias_position: int, alias_settings: dict) -> bool:
    position =  alias_settings.get("position", None)
    if position is None:
        return True
    if isinstance(position, list) and alias_position in position:
        return True
    return False

def _alias_paste(
    value: list[str],
    result: list[Token],
    command_arg: list[Token],
    alias_position: int,
) -> tuple[list[Token], list[int]]:
    alias_token = command_arg[alias_position]
    value_copy = [Token(v, alias_token.start, alias_token.end) for v in value]
    indices_to_remove = []

    for index, item in enumerate(value):
        if item.startswith(">#") and str_is_int(item[2:]):
            goto_index = int(item[2:])
            target_index = alias_position + goto_index

            if 0 <= target_index < len(command_arg):
                target_tok = command_arg[target_index]
                value_copy[index] = target_tok
                indices_to_remove.append(target_index)
                if goto_index < 0 and target_tok in result:
                    result.remove(target_tok)

        elif item.startswith("!#") and str_is_int(item[2:]):
            target_index = int(item[2:])
            if 0 <= target_index < len(command_arg):
                target_tok = command_arg[target_index]
                value_copy[index] = target_tok
                indices_to_remove.append(target_index)
                if target_index < alias_position and target_tok in result:
                    result.remove(target_tok)

    result.extend(value_copy)
    return result, indices_to_remove


def alias_parser(alias_dict: dict, command_arg: list[Token], mode: str) -> list[Token]:
    result: list[Token] = []
    global_removals = set()

    index = 0
    while index < len(command_arg):
        if index in global_removals:
            index += 1
            continue

        item_tok = command_arg[index]
        item_str = item_tok.value

        if item_str not in alias_dict:
            result.append(item_tok)
            index += 1
            continue

        item_dict = alias_dict.get(item_str, {})
        value = item_dict.get("value", ["NONE_ALIAS"])
        scope = item_dict.get("scope", "local")

        if (scope == mode) and (_alias_position_validate(index, item_dict)):
            result, removed_indices = _alias_paste(value, result, command_arg, index)
            for r_idx in removed_indices:
                global_removals.add(r_idx)
            global_removals.add(index)
        else:
            result.append(item_tok)

        index += 1

    for r_idx in sorted(global_removals, reverse=True):
        if r_idx < len(command_arg):
            command_arg.pop(r_idx)

    return result


def command_separators(command_arg: list[Token], token: str = "&&") -> list[list[Token]]:
    subarrays: list[list[Token]] = []
    current: list[Token] = []
    for item in command_arg:
        if item.value == token:
            if current:
                subarrays.append(current)
                current = []
        else:
            current.append(item)

    if current:
        subarrays.append(current)
    return subarrays

class Command:
    def __init__(self,  start: int, end: int, command: list[str]) -> None:
        self.start = start
        self.end = end
        self.command = command

class Token:
    def __init__(self, value: str, start: int, end: int) -> None:
        self.value = value
        self.start = start
        self.end = end

def tokenize_with_spans(text: str, use_shlex: bool, posix: bool) -> list[Token]:
    if not use_shlex:
        return [Token(m.group(0), m.start(), m.end()) for m in re.finditer(r'\S+', text)]
    lexer = shlex.shlex(text, posix=posix)
    lexer.whitespace_split = True
    tokens = []
    pos = 0
    for val in lexer:

        while pos < len(text) and text[pos].isspace():
            pos += 1
        start = pos

        end = lexer.instream.tell()

        while end > start and text[end - 1].isspace():
            end -= 1
        tokens.append(Token(val, start, end))
        pos = end
    return tokens


def pars_command(data: Data, final_pars: bool = True, text: str = "") -> list[Command]:
    result: list[Command] = []
    if final_pars:
        text = data.command

    try:
        tokens = tokenize_with_spans(
            text,
            use_shlex=bool(data.settings["shlex"]),
            posix=bool(data.settings["posix"])
        )
    except ValueError as e:
        if final_pars:
            post(e, data)
        else:
            add_notification(data, str(e))
        return []

    if not tokens:
        if final_pars:
            post("[pars_command]: not enough arguments", data)
        return []

    if data.settings["alias_globals"]:
        try:
            tokens = alias_parser(data.settings["alias_dict"], tokens, "global")
        except Exception as e:
            post(e, data)
            return []


    if data.settings["separator"]:
        command_groups = command_separators(tokens)
    else:
        command_groups = [tokens]


    for group in command_groups:
        if not group:
            continue
        if data.settings["alias_locals"]:
            try:
                group = alias_parser(data.settings["alias_dict"], group, "local")
            except Exception as e:
                post(e, data)
                return []

        if group:
            cmd_start = group[0].start
            cmd_end = group[-1].end
            cmd_args = [t.value for t in group]
            result.append(Command(start=cmd_start, end=cmd_end, command=cmd_args))

    return result
