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
    """
    Returns a function that keeps items for which filter_func returns True.

    :param filter_func: Predicate applied to each item
    :return: Function that filters a list

    >>> filterBy(lambda x: x > 1)([1, 2, 3])
    [2, 3]
    """
    return lambda x: list(filter(filter_func, x))


def filterEmpty() -> Callable[[list[Any]], list[Any]]:
    """
    Returns a function that removes empty strings from a list.

    :return: Function filtering empty strings

    >>> filterEmpty()(["a", "", " ", "b"])
    ['a', ' ', 'b']
    """
    return lambda x: list(filter(bool, x))


def conditionalPipe(predicate: Callable[[T], bool],
                     ifTrue: Callable[[T], U],
                     ifFalse: Callable[[T], U]) -> Callable[[T], U]:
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
    def pipe(x: T) -> U:
        """Apply ifTrue or ifFalse based on predicate(x)."""
        return ifTrue(x) if predicate(x) else ifFalse(x)
    return pipe


def branchPipelines(pipelines: list[Callable[[T], T]]) -> Callable[[list[T]], list[Pipe]]:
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
    def applyBranch(items: list[T]) -> list[Pipe]:
        """Apply each pipeline to its corresponding item and wrap the results in Pipes."""
        assert len(pipelines) == len(items), "Pipeline count must match item count"
        return [Pipe(item) | pipe for pipe, item in zip(pipelines, items)]
    return applyBranch


def applyAll(func: Callable[[T], U]) -> Callable[[list[T]], list[U]]:
    """
    Returns a function that applies func to every item in a list.

    :param func: Function to apply to each item
    :return: Function that maps func over a list

    >>> applyAll(lambda x: x * 2)([1, 2, 3])
    [2, 4, 6]
    """
    return lambda items: [func(item) for item in items]


# --- Control flow ---
def when(predicate: Callable[[T], bool], func: Callable[[T], U]) -> Callable[[T], T | U]:
    """
    Returns a function that runs func when predicate(value) is True, otherwise returns value unchanged.

    :param predicate: Condition to test each value
    :param func: Function to apply when predicate is True
    :return: Conditional transform

    >>> when(lambda x: x > 0, lambda x: x * 2)(3)
    6
    >>> when(lambda x: x > 0, lambda x: x * 2)(-3)
    -3
    """
    return conditionalPipe(predicate, func, identity)


def unless(predicate: Callable[[T], bool], func: Callable[[T], U]) -> Callable[[T], T | U]:
    """
    Returns a function that runs func when predicate(value) is False, otherwise returns value unchanged.

    :param predicate: Condition to test each value
    :param func: Function to apply when predicate is False
    :return: Conditional transform

    >>> unless(lambda x: x > 0, lambda x: x * 2)(-3)
    -6
    >>> unless(lambda x: x > 0, lambda x: x * 2)(3)
    3
    """
    return conditionalPipe(predicate, identity, func)


def dispatch(
    cases: dict[Any, Callable[[T], U]],
    key: Callable[[T], Any],
    default: Callable[[T], U] | None = None,
) -> Callable[[T], U | None]:
    """
    Returns a function that routes a value to a handler chosen by key(value).

    Falls back to default(value) when the key is missing and default is given,
    otherwise returns None.

    :param cases: Mapping from keys to handler functions
    :param key: Function that extracts the dispatch key from a value
    :param default: Optional fallback handler
    :return: Function that dispatches to the matching handler

    >>> fn = dispatch({1: lambda x: x + 10}, key=lambda x: x)
    >>> fn(1)
    11
    >>> fn(2) is None
    True
    >>> dispatch({}, key=lambda x: x, default=lambda x: -1)(5)
    -1
    """
    def fn(x: T) -> U | None:
        """Look up and call the handler for key(x), or the default handler."""
        handler: Callable[[T], U] | None = cases.get(key(x))
        if handler is not None:
            return handler(x)
        return default(x) if default is not None else None
    return fn


def complement(predicate: Callable[[T], bool]) -> Callable[[T], bool]:
    """
    Returns a predicate with the opposite truth value.

    :param predicate: Predicate to negate
    :return: Negated predicate

    >>> complement(lambda x: x > 0)(-1)
    True
    >>> complement(lambda x: x > 0)(1)
    False
    """
    return lambda x: not predicate(x)


def identity(value: T) -> T:
    """
    Returns the value unchanged.

    Useful as a no-op step or placeholder in a pipeline.

    :param value: Value to pass through
    :return: The same value

    >>> identity("abc")
    'abc'
    """
    return value


# --- Fallbacks / errors ---
def defaultWhen(predicate: Callable[[T], bool], default: T) -> Callable[[T], T]:
    """
    Returns value if predicate(value) is True, otherwise returns default.

    Use ``predicate=lambda v: v is not None`` if you only want to replace None.

    :param predicate: Condition to test the value
    :param default: Fallback value when predicate is False
    :return: Function that applies the default

    >>> defaultWhen(lambda v: v is not None, 9)(None)
    9
    >>> defaultWhen(lambda v: v is not None, 9)(0)
    0
    """
    return lambda x: x if predicate(x) else default


def whenPresent(func: Callable[[T], U]) -> Callable[[T | None], U | None]:
    """
    Returns a function that applies func only when value is not None.

    :param func: Function to apply to non-None values
    :return: Function returning None for None, otherwise func(value)

    >>> whenPresent(str.upper)("abc")
    'ABC'
    >>> whenPresent(str.upper)(None) is None
    True
    """
    return lambda x: func(x) if x is not None else None


def tryCatch(func: Callable[[T], U], onError: Callable[[T, Exception], U]) -> Callable[[T], U]:
    """
    Returns a function that runs func and falls back to onError(value, error) on Exception.

    :param func: Function to run
    :param onError: Handler receiving the original value and the raised Exception
    :return: Function that returns func(value) or the onError result

    >>> tryCatch(lambda x: 10 // x, lambda x, e: f"error:{x}")(2)
    5
    >>> tryCatch(lambda x: 10 // x, lambda x, e: f"error:{x}")(0)
    'error:0'
    """
    def fn(x: T) -> U:
        """Run func(x), returning onError(x, error) if it raises Exception."""
        try:
            return func(x)
        except Exception as e:
            return onError(x, e)
    return fn


def safe(func: Callable[[T], U]) -> Callable[[T], U | None]:
    """
    Returns a function that runs func and returns None if it raises Exception.

    :param func: Function to run
    :return: Function returning func(value) or None on Exception

    >>> safe(lambda x: 10 // x)(2)
    5
    >>> safe(lambda x: 10 // x)(0) is None
    True
    """
    return tryCatch(func, lambda x, e: None)


def validate(predicate: Callable[[T], bool], message: str = "Validation failed") -> Callable[[T], T]:
    """
    Returns a guard function that raises ValueError(message) when predicate(value) is False.

    :param predicate: Condition the value must satisfy
    :param message: Error message for the ValueError
    :return: Function that validates and returns the value

    >>> validate(lambda x: x > 0)(1)
    1
    >>> validate(lambda x: x > 0, "must be positive")(0)
    Traceback (most recent call last):
        ...
    ValueError: must be positive
    """
    def fn(x: T) -> T:
        """Raise ValueError when predicate(x) is False, otherwise return x."""
        if not predicate(x):
            raise ValueError(message)
        return x
    return fn


def expectNotNull(message: str = "Value is None") -> Callable[[T | None], T]:
    """
    Returns a guard function that raises ValueError(message) when value is None.

    :param message: Error message for the ValueError
    :return: Function that rejects None and returns the value otherwise

    >>> expectNotNull()(0)
    0
    >>> expectNotNull("missing")(None)
    Traceback (most recent call last):
        ...
    ValueError: missing
    """
    def fn(x: T | None) -> T:
        """Raise ValueError when x is None, otherwise return x."""
        if x is None:
            raise ValueError(message)
        return x
    return fn


# --- Collections ---
def excludeBy(predicate: Callable[[T], bool]) -> Callable[[list[T]], list[T]]:
    """
    Returns a function that keeps items for which predicate returns False.

    This is the inverse of filterBy.

    :param predicate: Predicate applied to each item
    :return: Function that filters out matching items

    >>> excludeBy(lambda x: x % 2 == 0)([1, 2, 3, 4])
    [1, 3]
    """
    return lambda x: [y for y in x if not predicate(y)]


def flatMap(func: Callable[[T], Iterable[U]]) -> Callable[[list[T]], list[U]]:
    """
    Returns a function that applies func to each item and flattens the results one level.

    :param func: Function returning an iterable for each item
    :return: Function that maps and flattens a list

    >>> flatMap(lambda x: [x, x * 10])([1, 2])
    [1, 10, 2, 20]
    """
    return lambda x: [out for item in x for out in func(item)]


def firstWhere(predicate: Callable[[T], bool], default: T | None = None) -> Callable[[list[T]], T | None]:
    """
    Returns a function that returns the first item matching predicate, or default.

    :param predicate: Condition to test each item
    :param default: Value returned when no item matches (None by default)
    :return: Function that finds the first matching item

    >>> firstWhere(lambda x: x > 2)([1, 2, 3, 4])
    3
    >>> firstWhere(lambda x: x > 9, -1)([1, 2])
    -1
    """
    def fn(x: list[T]) -> T | None:
        """Return the first item matching predicate, or default."""
        return next((item for item in x if predicate(item)), default)
    return fn


def first() -> Callable[[list[T]], T | None]:
    """
    Returns a function that returns the first item of a list, or None if it is empty.

    :return: Function that retrieves the first item

    >>> first()([1, 2])
    1
    >>> first()([]) is None
    True
    """
    return lambda x: x[0] if x else None


def last() -> Callable[[list[T]], T | None]:
    """
    Returns a function that returns the last item of a list, or None if it is empty.

    :return: Function that retrieves the last item

    >>> last()([1, 2])
    2
    >>> last()([]) is None
    True
    """
    return lambda x: x[-1] if x else None


def take(n: int) -> Callable[[list[T]], list[T]]:
    """
    Returns a function that takes the first n items of a list.

    :param n: Number of items to keep
    :return: Function that slices a list

    >>> take(2)([1, 2, 3])
    [1, 2]
    """
    return lambda x: x[:n]


def skip(n: int) -> Callable[[list[T]], list[T]]:
    """
    Returns a function that drops the first n items of a list.

    :param n: Number of items to skip
    :return: Function that slices a list

    >>> skip(2)([1, 2, 3])
    [3]
    """
    return lambda x: x[n:]


def unique() -> Callable[[list[T]], list[T]]:
    """
    Returns a function that removes duplicate items while preserving order.

    Items must be hashable.

    :return: Function that deduplicates a list

    >>> unique()([1, 2, 1, 3, 2])
    [1, 2, 3]
    """
    return lambda x: list(dict.fromkeys(x))


def sortBy(key: Callable[[T], Any]) -> Callable[[list[T]], list[T]]:
    """
    Returns a function that returns a new list sorted by key(item).

    :param key: Function that extracts the sort key from each item
    :return: Function that sorts a list

    >>> sortBy(lambda x: -x)([1, 3, 2])
    [3, 2, 1]
    """
    return lambda x: sorted(x, key=key)


def groupBy(key: Callable[[T], Any]) -> Callable[[list[T]], dict[Any, list[T]]]:
    """
    Returns a function that groups items into a dict keyed by key(item).

    Encounter order is preserved within each group.

    :param key: Function that extracts the group key from each item
    :return: Function that returns a dict of grouped lists

    >>> groupBy(lambda x: x % 2)([1, 2, 3, 4])
    {1: [1, 3], 0: [2, 4]}
    """
    def fn(x: list[T]) -> dict[Any, list[T]]:
        """Group items by key(item), preserving encounter order in each bucket."""
        groups: dict[Any, list[T]] = {}
        for item in x:
            groups.setdefault(key(item), []).append(item)
        return groups
    return fn


def partition(predicate: Callable[[T], bool]) -> Callable[[list[T]], tuple[list[T], list[T]]]:
    """
    Returns a function that splits items into (matching, non_matching) lists.

    The input list is not mutated and each list preserves the original order.

    :param predicate: Condition used to split items
    :return: Function returning a tuple of (matching, non_matching)

    >>> partition(lambda x: x % 2 == 0)([1, 2, 3, 4])
    ([2, 4], [1, 3])
    """
    def fn(x: list[T]) -> tuple[list[T], list[T]]:
        """Split x into matching and non-matching lists."""
        return [i for i in x if predicate(i)], [i for i in x if not predicate(i)]
    return fn


def reduce(func: Callable[[U, T], U], initial: U) -> Callable[[list[T]], U]:
    """
    Returns a function that folds a list into a single value using func(acc, item).

    :param func: Binary function receiving the accumulator and the next item
    :param initial: Starting accumulator value
    :return: Function that reduces a list

    >>> reduce(lambda acc, x: acc + x, 0)([1, 2, 3])
    6
    """
    def run(x: list[T]) -> U:
        """Fold x starting from initial."""
        nonlocal initial
        acc: U = initial
        for item in x:
            acc = func(acc, item)
        return acc
    return run


# --- Side effects / composition ---
def tap(func: Callable[[T], Any]) -> Callable[[T], T]:
    """
    Returns a function that calls func(value) for side effects and returns value unchanged.

    :param func: Side-effect function
    :return: Function that performs the side effect and passes the value through

    >>> seen = []
    >>> tap(seen.append)(5)
    5
    >>> seen
    [5]
    """
    def run(x: T) -> T:
        """Call func(x) for its side effect, then return x."""
        func(x)
        return x
    return run


def log(label: str = "") -> Callable[[T], T]:
    """
    Returns a function that prints label followed by the value and returns the value unchanged.

    :param label: Optional text printed before the value
    :return: Function that logs and passes the value through

    >>> log("value: ")(42)
    value: 42
    42
    """
    return tap(lambda x: print(f"{label}{x}"))


def compose(*fns: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """
    Returns a function that applies fns left to right to a value.

    :param fns: Functions to apply in order
    :return: Composed function

    >>> compose(lambda x: x + 1, lambda x: x * 2)(3)
    8
    """
    def fn(x: Any) -> Any:
        """Apply each function in order, threading the value through."""
        for f in fns:
            x = f(x)
        return x
    return fn


def fanOut(*pipelines: Callable[[T], Any]) -> Callable[[T], list[Any]]:
    """
    Returns a function that applies every pipeline to the same value and collects the results.

    :param pipelines: Functions to apply to the value
    :return: Function returning a list of results in pipeline order

    >>> fanOut(lambda x: x + 1, lambda x: x * 2)(3)
    [4, 6]
    """
    return lambda x: list(map(lambda y: y(x), pipelines))
