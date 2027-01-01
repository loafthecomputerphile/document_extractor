from __future__ import annotations
from typing import Callable, Any


__all__ = ["Pipe"]


class Pipe():
    """
    A small mutable wrapper that chains single-value transformations with ``|``.

    >>> (Pipe(3) | (lambda x: x + 1)).get()
    4
    """

    def __init__(self, value: Any) -> None:
        """
        Stores the initial value.

        :param value: Value carried through the pipe
        :return: None

        >>> Pipe(5).get()
        5
        """
        self.value: Any = value

    def __or__(self, func: Callable[[Any], Any]) -> Pipe:
        """
        Applies func to the current value and returns this pipe for chaining.

        :param func: Function to apply to the current value
        :return: This Pipe instance with the updated value

        >>> (Pipe(3) | (lambda x: x + 1) | (lambda x: x * 2)).get()
        8
        """
        self.value = func(self.value)
        return self

    def get(self) -> Any:
        """
        Returns the current value.

        :return: The value carried by the pipe

        >>> Pipe("hello").get()
        'hello'
        """
        return self.value

    def __str__(self) -> str:
        """
        Returns the current value as a string.

        :return: String representation of the current value

        >>> str(Pipe(42))
        '42'
        """
        return str(self.value)
