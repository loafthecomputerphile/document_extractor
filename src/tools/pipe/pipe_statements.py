from __future__ import annotations
from typing import Callable, TypeVar, Any, Iterable

from .pipe import Pipe


T = TypeVar("T")
U = TypeVar("U")

__all__ = [
    "filterBy",
    "filterEmpty",
    "conditionalPipe",
    "branchPipelines",
    "applyAll",
    "when",
    "unless",
    "dispatch",
    "complement",
    "identity",
    "defaultWhen",
    "whenPresent",
    "tryCatch",
    "safe",
    "validate",
    "expectNotNull",
    "excludeBy",
    "flatMap",
    "firstWhere",
    "first",
    "last",
    "take",
    "skip",
    "unique",
    "sortBy",
    "groupBy",
    "partition",
    "reduce",
    "tap",
    "log",
    "compose",
    "fanOut",
]


def filterBy(filter_func: Callable[[T], bool]) -> Callable[[list[T]], list[T]]:
    return lambda x: list(filter(filter_func, x))


def filterEmpty() -> Callable[[list[Any]], list[Any]]:
    """
    Returns a function that removes empty strings from a list.

    :return: Function filtering empty strings

    >>> filterEmpty()(["a", "", " ", "b"])
    ['a', ' ', 'b']
    """
    return lambda x: list(filter(bool, x))


def conditionalPipe(predicate: Callable[[Any], bool],
                    ifTrue: Callable[[Any], Any],
                    ifFalse: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """
    Returns a function that applies ifTrue if predicate is true else ifFalse.

    :param predicate: Function returning bool
    :param ifTrue: Function applied if predicate is True
    :param ifFalse: Function applied if predicate is False
    :return: Conditional function

    >>> cond = conditionalPipe(lambda x: x > 0, lambda x: "pos", lambda x: "neg")
    >>> cond(10)
    'pos'
    >>> cond(-1)
    'neg'
    """
    def pipe(x: Any) -> Any:
        return ifTrue(x) if predicate(x) else ifFalse(x)
    return pipe


def branchPipelines(pipelines: list[Callable[[T], T]]) -> Callable[[list[T]], list[Pipe[T]]]:
    """
    Given a list of pipelines (functions from T to T), returns a function that applies each pipeline
    to its corresponding item in a list and wraps results in Pipe instances.

    :param pipelines: list of callable pipelines, one per item
    :return: Function that applies pipelines to a list of items

    >>> def up(s: str) -> str:
    ...     return s.upper()
    >>> def rev(s: str) -> str:
    ...     return s[::-1]
    >>> pipes = [up, rev]
    >>> func = branchPipelines(pipes)
    >>> results = func(["hello", "world"])
    >>> [p.get() for p in results]
    ['HELLO', 'dlrow']
    """
    def applyBranch(items: list[T]) -> list[Pipe[T]]:
        assert len(pipelines) == len(items), "Pipeline count must match item count"
        return [Pipe(item) | pipe for pipe, item in zip(pipelines, items)]
    return applyBranch


def applyAll(func: Callable[[T], U]) -> Callable[[list[T]], list[U]]:
    return lambda items: [func(item) for item in items]


# --- Control flow ---
def when(predicate: Callable[[T], bool], func: Callable[[T], U]) -> Callable[[T], T | U]:
    # Runs func(value) if predicate(value) is True, otherwise passes value through unchanged.
    return conditionalPipe(predicate, func, identity)


def unless(predicate: Callable[[T], bool], func: Callable[[T], U]) -> Callable[[T], T | U]:
    # Inverse of when: runs func(value) only if predicate(value) is False, else passes value through.
    return conditionalPipe(predicate, identity, func)


def dispatch(
    cases: dict[Any, Callable[[T], U]],
    key: Callable[[T], Any],
    default: Callable[[T], U] | None = None,
) -> Callable[[T], U | None]:
    # Multi-way branch: computes key(value), looks it up in cases, and calls that handler.
    # Falls back to default(value) if given, otherwise returns None.
    def fn(x: T) -> U | None:
        handler: Callable[[T], U] | None = cases.get(key(x))
        if handler is not None:
            return handler(x)
        return default(x) if default is not None else None
    return fn


def complement(predicate: Callable[[T], bool]) -> Callable[[T], bool]:
    # Returns a predicate with the logic negated, so you can reuse one without rewriting the lambda.
    return lambda x: not predicate(x)


def identity(value: T) -> T:
    # Returns value unchanged. Useful as a no-op step / placeholder in a pipeline.
    return value


# --- Fallbacks / errors ---
def defaultWhen(predicate: Callable[[T], bool], default: T) -> Callable[[T], T]:
    # Returns value if predicate(value) is True, otherwise default.
    # Use predicate=lambda v: v is not None if you only want to replace None.
    return lambda x: x if predicate(x) else default


def whenPresent(func: Callable[[T], U]) -> Callable[[T | None], U | None]:
    # Calls func(value) only when value is not None; otherwise returns None.
    # Good for optional extracted fields.
    return lambda x: func(x) if x is not None else None


def tryCatch(func: Callable[[T], U], onError: Callable[[T, Exception], U]) -> Callable[[T], U]:
    # Runs func(value); if it raises Exception, calls onError(value, error) and returns that instead.
    def fn(x: T) -> U:
        try:
            return func(x)
        except Exception as e:
            return onError(x, e)
    return fn


def safe(func: Callable[[T], U]) -> Callable[[T], U | None]:
    # Runs func(value) and returns None on Exception instead of raising.
    # Same idea as tryCatch with a handler that ignores the error.
    return tryCatch(func, lambda x, e: None)


def validate(predicate: Callable[[T], bool], message: str = "Validation failed") -> Callable[[T], T]:
    # Raises ValueError(message) if predicate(value) is False, else returns value unchanged.
    # Useful as a guard step for trust boundaries.
    def fn(x: T) -> T:
        if not predicate(x):
            raise ValueError(message)
        return x
    return fn


def expectNotNull(message: str = "Value is None") -> Callable[[T | None], T]:
    # Raises ValueError(message) if value is None, else returns value with the None narrowed out.
    def fn(x: T | None) -> T:
        if x is None:
            raise ValueError(message)
        return x
    return fn


# --- Collections ---
def excludeBy(predicate: Callable[[T], bool]) -> Callable[[list[T]], list[T]]:
    # Keeps items for which predicate is False.
    # Already have filterBy (keeps items where predicate is True) — this is its inverse.
    return lambda x: [y for y in x if not predicate(y)]


def flatMap(func: Callable[[T], Iterable[U]]) -> Callable[[list[T]], list[U]]:
    # Applies func to each item and flattens the results one level.
    # E.g. one extracted entry producing several values.
    return lambda x: [out for item in x for out in func(item)]


def firstWhere(predicate: Callable[[T], bool], default: T | None = None) -> Callable[[list[T]], T | None]:
    # Returns the first item matching predicate, or default (None by default).
    def fn(x: list[T]) -> T | None:
        return next((item for item in x if predicate(item)), default)
    return fn


def first() -> Callable[[list[T]], T | None]:
    # Returns the first item, or None if the list is empty.
    return lambda x: x[0] if x else None


def last() -> Callable[[list[T]], T | None]:
    # Returns the last item, or None if the list is empty.
    return lambda x: x[-1] if x else None


def take(n: int) -> Callable[[list[T]], list[T]]:
    # Returns the first n items.
    return lambda x: x[:n]


def skip(n: int) -> Callable[[list[T]], list[T]]:
    # Drops the first n items and returns the rest.
    return lambda x: x[n:]


def unique() -> Callable[[list[T]], list[T]]:
    # Removes duplicate items while preserving order.
    # Uses dict.fromkeys, so items must be hashable.
    return lambda x: list(dict.fromkeys(x))


def sortBy(key: Callable[[T], Any]) -> Callable[[list[T]], list[T]]:
    # Returns a new list sorted by key(item). Does not mutate the input.
    return lambda x: sorted(x, key=key)


def groupBy(key: Callable[[T], Any]) -> Callable[[list[T]], dict[Any, list[T]]]:
    # Groups items into a dict keyed by key(item), preserving encounter order in each bucket.
    def fn(x: list[T]) -> dict[Any, list[T]]:
        groups: dict[Any, list[T]] = {}
        for item in x:
            groups.setdefault(key(item), []).append(item)
        return groups
    return fn


def partition(predicate: Callable[[T], bool]) -> Callable[[list[T]], tuple[list[T], list[T]]]:
    # Splits items into (matching, non_matching) as two new lists without mutating the input.
    def fn(x: list[T]) -> tuple[list[T], list[T]]:
        return [i for i in x if predicate(i)], [i for i in x if not predicate(i)]
    return fn


# Splits items into (matching, non_matching) as two lists.
def reduce(func: Callable[[U, T], U], initial: U) -> Callable[[list[T]], U]:
    # Folds the list into one value: acc = func(acc, item), starting from initial.
    def run(x: list[T]) -> U:
        nonlocal initial
        acc: U = initial
        for item in x:
            acc = func(acc, item)
        return acc
    return run


# --- Side effects / composition ---
def tap(func: Callable[[T], Any]) -> Callable[[T], T]:
    # Calls func(value) for side effects (logging, collecting) and returns value unchanged.
    # Drop it anywhere in a pipe without changing the data.
    def run(x: T) -> T:
        func(x)
        return x
    return run


def log(label: str = "") -> Callable[[T], T]:
    # Prints label + value and returns value unchanged.
    # Just tap(lambda v: print(f"{label}{v}")) — tap covers it if you don't want both.
    return tap(lambda x: print(f"{label}{x}"))


def compose(*fns: Callable[[Any], Any]) -> Callable[[Any], Any]:
    # Returns a function that applies fns left to right to a value.
    def fn(x: Any) -> Any:
        for f in fns:
            x = f(x)
        return x
    return fn


def fanOut(*pipelines: Callable[[T], Any]) -> Callable[[T], list[Any]]:
    # Applies every pipeline to the same value and returns all results as a list.
    # Inverse of branchPipelines, which maps one pipeline per list item.
    return lambda x: list(map(lambda y: y(x), pipelines))
