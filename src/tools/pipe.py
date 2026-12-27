from __future__ import annotations
from typing import Callable, TypeVar, Generic

T = TypeVar("T")


class Pipe(Generic[T]):
    def __init__(self, value: T) -> None:
        self.value: T = value

    def __or__(self, func: Callable[[T], T]) -> Pipe:
        self.value = func(self.value)
        return self

    def get(self) -> T:
        return self.value

    def __str__(self) -> str:
        return str(self.value)


def getAfter(substring: str) -> Callable[[str], str]:
    """
    gets all text between the starting substring "substring: str" and the
     newline after the found text

    :param substring: starting substring

    >>> text: str = "hello: world \\n lmao"\n
    >>> print(getAfter("hello:")(text))\n
    >>> " world "
    """

    return lambda s: s.split(substring)[1].split("\n")[0]
