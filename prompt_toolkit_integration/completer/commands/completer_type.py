from typing import Any

class PathCompleterType: ...

class PositionCompleterType:
    def __init__(self, pos: set[int], body: Any) -> None:
        self.pos = pos
        self.body = body