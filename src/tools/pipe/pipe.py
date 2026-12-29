from __future__ import annotations
from typing import Callable, Any


__all__ = ["Pipe"]


class Pipe():

    def __init__(self, value: Any) -> None:
        self.value: Any = value

    def __or__(self, func: Callable[[Any], Any]) -> Pipe:
        self.value = func(self.value)
        return self

    def get(self) -> Any:
        return self.value

    def __str__(self) -> str:
        return str(self.value)
