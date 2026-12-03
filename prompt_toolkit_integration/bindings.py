from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.key_binding.bindings.named_commands import unix_word_rubout

bindings = KeyBindings()

@bindings.add("c-q")
def _(event):
    event.current_buffer.text = ""

@bindings.add("c-w")
def _(event):
    unix_word_rubout(event)

@bindings.add("c-left")
def _(event):
    buff = event.app.current_buffer
    pos = buff.document.find_previous_word_beginning()
    if pos:
        buff.cursor_position += pos

@bindings.add("c-right")
def _(event):
    buff = event.app.current_buffer
    pos = buff.document.find_next_word_ending()
    if pos:
        buff.cursor_position += pos

@bindings.add("escape", "enter")
def _(event):
    event.current_buffer.insert_text("\n")