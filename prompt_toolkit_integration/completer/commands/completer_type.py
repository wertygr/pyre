from typing import Any

class PathCompleterType: ...

class SliceCompleterType:
    def __init__(self, start: int = 0, end: int|None = None) -> None:
        self.pos = (start, end)
    def validate(self, n: int) -> bool:
        if n < self.pos[0]: return False
        if self.pos[1] is None or n <= self.pos[1]: return True
        return False

class PositionCompleterType:
    def __init__(self, pos: set[int]|SliceCompleterType, body: Any) -> None:
        self.pos = pos
        self.body = body
    def validate(self, n: int) -> bool:
        if isinstance(self.pos, SliceCompleterType):
            return self.pos.validate(n)
        return n in self.pos