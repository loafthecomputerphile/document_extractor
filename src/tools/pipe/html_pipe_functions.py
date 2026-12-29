import re
from typing import Callable, Any
from bs4 import BeautifulSoup, Tag


__all__ = [
    "select_one",
    "select_all",
    "parse",
    "by_text",
    "parent",
    "next_el",
    "prev_el",
    "next_sib",
    "prev_sib",
    "text",
    "attr",
    "nth",
]


def select_one(selector: str) -> Callable[[BeautifulSoup | Tag], Tag | None]:
    return lambda soup: soup.select_one(selector)


def select_all(selector: str) -> Callable[[BeautifulSoup | Tag], list[Tag]]:
    return lambda soup: soup.select(selector)


# --- Parsing ---
def parse(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


# --- Selection & Text Search ---
def by_text(text: str, tag: str | None = None, exact: bool = False) -> Callable[[BeautifulSoup | Tag], Tag | None]:
    pattern: re.Pattern[str] = re.compile(
        f"^{re.escape(text)}$" if exact else re.escape(text),
        re.I
    )

    def _find(el: BeautifulSoup | Tag) -> Tag | None:
        nonlocal pattern
        # Matches even if text is split across nested child tags
        candidates = el.find_all(tag) if tag else el.find_all(True)
        return next((
            t for t in candidates if pattern.search(t.get_text(strip=True))
        ), None)
    return _find


# --- DOM Traversal (Move Anywhere) ---
def parent(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    return lambda el: el.find_parent(tag) if tag else el.parent


def next_el(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    return lambda el: el.find_next(tag)


def prev_el(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    return lambda el: el.find_previous(tag)


def next_sib(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    return lambda el: el.find_next_sibling(tag)


def prev_sib(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    return lambda el: el.find_previous_sibling(tag)


# --- Extraction ---
def text(strip: bool = True) -> Callable[[Tag], str]:
    return lambda el: el.get_text(strip=strip)


def attr(name: str, default: Any = None) -> Callable[[Tag], Any]:
    return lambda el: el.get(name, default)


# --- List & Collection Helpers ---
def nth(index: int) -> Callable[[list[Any]], Any]:
    return lambda items: (
        items[index] if -len(items) <= index < len(items)
        else None
    )


