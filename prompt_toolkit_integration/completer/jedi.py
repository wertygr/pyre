import linecache

from core.core import Data, post

import jedi
from prompt_toolkit.completion import(
    Completion,
    DynamicCompleter,
    Completer,
    CompleteEvent
)
from prompt_toolkit.document import Document

def get_full_history(data: Data) -> str:
    text = ""
    for i in range(data._repl_cache_id + 1):
        f_name = f"<py_repl_{i}>"
        if not(f_name in linecache.cache):
            continue
        text = text + "".join(linecache.getlines(f_name)) + "\n"
    return text

def jedi_completer(document: Document, complete_event: CompleteEvent, data: Data):
    history_text = get_full_history(data)
    current_text = document.text

    full_code = history_text + current_text
    history_lines = history_text.count("\n")

    cursor_row = (document.cursor_position_row + 1) + history_lines
    cursor_col = document.cursor_position_col

    try:
        script = jedi.Script(code=full_code)
        for comp in script.complete(cursor_row, cursor_col):
            already_typed_len = len(comp.name) - len(comp.complete)
            yield Completion(
                text=comp.name,
                start_position=-already_typed_len,
                display=comp.name,
                display_meta=comp.type
            )
    except Exception as e:
        post(e, data)
        return

class JediCompleter(Completer):
    def __init__(self, data):
        self.data = data
    def get_completions(self, document: Document, complete_event: CompleteEvent):
        pass
    async def get_completions_async(self, document: Document, complete_event: CompleteEvent):
        for completion in jedi_completer(document, complete_event, self.data):
            yield completion

def make_jedi_completer(data):
    return DynamicCompleter(lambda: JediCompleter(data))