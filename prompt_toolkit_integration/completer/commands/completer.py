from typing import Iterable

from .completer_type import PositionCompleterType, PathCompleterType
from prompt_toolkit.document import Document

from core.core import Data, post
from pyre_pars_command import pars_command

from prompt_toolkit.completion import Completer, Completion, PathCompleter

import core.command

class CompleteState:
    def __init__(self, data: Data, document: Document, complete_event, path_complete) -> None:
        self.data = data
        self.document = document
        self.complete_event = complete_event
        self.path_completer = path_complete

class CommandCompletion(Completer):
    def __init__(self, data: Data) -> None:
        self.data = data
        self.path_completer = PathCompleter()
    def _resolve_node(self, node, arg_index, current_word, document, complete_event):
        if node is None:
            return

        if isinstance(node, PositionCompleterType):
            if node.validate(arg_index):
                yield from self._resolve_node(
                    node.body, arg_index, current_word, document, complete_event
                )
            return

        if isinstance(node, PathCompleterType):
            sub_doc = Document(text=current_word, cursor_position=len(current_word))
            yield from self.path_completer.get_completions(sub_doc, complete_event)
            return

        if callable(node):
            try:
                res = node(CompleteState(self.data, document, complete_event, self.path_completer))
            except Exception as e:
                post(e, self.data)
                return
            yield from self._resolve_node(res, arg_index, current_word, document, complete_event)
            return

        if isinstance(node, dict):
            candidates = node.keys()
        elif isinstance(node, Iterable) and not isinstance(node, (str, bytes)):
            candidates = node
        else:
            return

        for item in candidates:
            if isinstance(item, str):
                if item.startswith(current_word):
                    yield Completion(item, start_position=-len(current_word))
            else:
                yield from self._resolve_node(
                    item, arg_index, current_word, document, complete_event
                )


    def get_completions(self, document, complete_event):
        full_text = document.text
        cursor = document.cursor_position
        commands = pars_command(self.data, False, full_text)

        trailing_space = (cursor == 0) or full_text[cursor - 1].isspace()

        active_cmd = None
        for idx, cmd in enumerate(commands):
            next_start = commands[idx + 1].start if idx + 1 < len(commands) else len(full_text)
            if cmd.start <= cursor <= next_start:

                between = full_text[cmd.end:cursor]
                if "&&" not in between:
                    active_cmd = cmd
                break

        if active_cmd is None:
            current_cmd = []
            current_word = ""
        else:

            prefix_commands = pars_command(self.data, False, full_text[active_cmd.start:cursor])
            tokens_before_cursor = prefix_commands[-1].command if prefix_commands else []

            if trailing_space:
                current_cmd = tokens_before_cursor
                current_word = ""
            else:
                current_word = tokens_before_cursor.pop() if tokens_before_cursor else ""
                current_cmd = tokens_before_cursor

        plugins = [i for i in self.data.settings["plugin"] if i not in core.command.completer_map]
        aliases = self.data.settings["alias_dict"]

        node = {
            **core.command.completer_map,
            ** dict.fromkeys(plugins),
            ** dict.fromkeys(i for i in aliases.keys() if aliases[i].get("position", None) == None or len(current_cmd) in aliases[i].get("position", {})),
        }
        for token in current_cmd:
            if isinstance(node, dict) and token in node:
                node = node[token]
            else:
                if isinstance(node, dict):
                    return
                break

        arg_index = len(current_cmd)
        yield from self._resolve_node(node, arg_index, current_word, document, complete_event)