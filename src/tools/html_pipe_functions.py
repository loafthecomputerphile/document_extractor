import re
from typing import Callable, Any
from bs4 import BeautifulSoup, Tag


def parse_html(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


def select_one(selector: str) -> Callable[[BeautifulSoup | Tag], Tag | None]:
    return lambda soup: soup.select_one(selector)


def select_all(selector: str) -> Callable[[BeautifulSoup | Tag], list[Tag]]:
    return lambda soup: soup.select(selector)


def get_text(tag: Tag) -> str:
    return tag.get_text(strip=True)


def get_attr(attr: str) -> Callable[[Tag], str]:
    return lambda tag: str(tag[attr])


# --- Parsing ---
def parse(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


# --- Selection & Text Search ---
def css(selector: str) -> Callable[[BeautifulSoup | Tag], Tag | None]:
    return lambda el: el.select_one(selector)


def css_all(selector: str) -> Callable[[BeautifulSoup | Tag], list[Tag]]:
    return lambda el: el.select(selector)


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
def each(func: Callable[[Any], Any]) -> Callable[[list[Any]], list[Any]]:
    return lambda items: [func(item) for item in items]


def nth(index: int) -> Callable[[list[Any]], Any]:
    return lambda items: (
        items[index] if -len(items) <= index < len(items)
        else None
    )


def filter_by(func: Callable[[Any], bool]) -> Callable[[list[Any]], list[Any]]:
    return lambda items: [item for item in items if func(item)]
