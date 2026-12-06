from prompt_toolkit.enums import EditingMode
from prompt_toolkit.application.current import get_app
from core.core import Data

def bottom_toolbar(data: Data) -> str:
    app = get_app()
    doc = app.current_buffer.document
    left = f" {doc.cursor_position_row + 1}:{doc.cursor_position_col + 1}"
    right = (
        f"{str(app.vi_state.input_mode).split('.')[-1]} "
        if app.editing_mode == EditingMode.VI
        else ""
    )
    padding = max(1, app.output.get_size().columns - len(left) - len(right))
    notifications = f"\n{"\n".join(data.prompt.notifications)}" if data.prompt.notifications else ""
    return f"{left}{' ' * padding}{right}{notifications}"
