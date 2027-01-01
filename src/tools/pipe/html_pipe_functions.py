import re
from typing import Callable, Any
from bs4 import BeautifulSoup, Tag


__all__ = [
    "selectOne",
    "selectAll",
    "parse",
    "byText",
    "parent",
    "nextElement",
    "prevElement",
    "nextSibling",
    "prevSibling",
    "text",
    "attr",
    "nth",
]


def selectOne(selector: str) -> Callable[[BeautifulSoup | Tag], Tag | None]:
    """
    Returns a function that selects the first element matching a CSS selector.

    :param selector: CSS selector
    :return: Function returning the first matching Tag or None

    >>> soup = parse("<p class='a'>x</p><p class='a'>y</p>")
    >>> selectOne("p.a")(soup)
    <p class="a">x</p>
    """
    return lambda soup: soup.select_one(selector)


def selectAll(selector: str) -> Callable[[BeautifulSoup | Tag], list[Tag]]:
    """
    Returns a function that selects all elements matching a CSS selector.

    :param selector: CSS selector
    :return: Function returning a list of matching Tags

    >>> soup = parse("<p>x</p><p>y</p>")
    >>> [tag.get_text() for tag in selectAll("p")(soup)]
    ['x', 'y']
    """
    return lambda soup: soup.select(selector)


# --- Parsing ---
def parse(html: str) -> BeautifulSoup:
    """
    Parses an HTML string into a BeautifulSoup document using the lxml parser.

    :param html: HTML markup
    :return: Parsed BeautifulSoup document

    >>> parse("<p>hello</p>").find("p").get_text()
    'hello'
    """
    return BeautifulSoup(html, "lxml")


# --- Selection & Text Search ---
def byText(text: str, tag: str | None = None, exact: bool = False) -> Callable[[BeautifulSoup | Tag], Tag | None]:
    """
    Returns a function that finds the first element whose text matches the given text.

    Matching is case-insensitive. When exact is False, any element containing the text
    qualifies; when exact is True, the element's stripped text must equal it.

    :param text: Text to search for
    :param tag: Optional tag name to restrict the search
    :param exact: If True, match the full stripped text of the element
    :return: Function returning the first matching Tag or None

    >>> soup = parse("<p>Hello</p><p>World</p>")
    >>> byText("Hello", tag="p")(soup)
    <p>Hello</p>
    >>> byText("hello", tag="p")(soup)
    <p>Hello</p>
    >>> byText("Hel", tag="p", exact=True)(soup) is None
    True
    """
    pattern: re.Pattern[str] = re.compile(
        f"^{re.escape(text)}$" if exact else re.escape(text),
        re.I
    )

    def findElement(el: BeautifulSoup | Tag) -> Tag | None:
        """Find the first candidate element whose stripped text matches the pattern."""
        nonlocal pattern
        # Matches even if text is split across nested child tags
        candidates = el.find_all(tag) if tag else el.find_all(True)
        return next((
            t for t in candidates if pattern.search(t.get_text(strip=True))
        ), None)
    return findElement


# --- DOM Traversal (Move Anywhere) ---
def parent(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    """
    Returns a function that moves from an element to its parent or nearest matching ancestor.

    :param tag: Optional ancestor tag name to search for
    :return: Function returning the parent/ancestor Tag or None

    >>> soup = parse("<div><p>hello</p></div>")
    >>> p = soup.find("p")
    >>> parent()(p).name
    'div'
    >>> parent("html")(p).name
    'html'
    """
    return lambda el: el.find_parent(tag) if tag else el.parent


def nextElement(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    """
    Returns a function that finds the next element after a Tag in document order.

    :param tag: Optional tag name to match
    :return: Function returning the next Tag or None

    >>> soup = parse("<p>a</p><div>b</div>")
    >>> p = soup.find("p")
    >>> nextElement()(p).name
    'div'
    >>> nextElement("div")(p).name
    'div'
    """
    return lambda el: el.find_next(tag)


def prevElement(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    """
    Returns a function that finds the previous element before a Tag in document order.

    :param tag: Optional tag name to match
    :return: Function returning the previous Tag or None

    >>> soup = parse("<p>a</p><div>b</div>")
    >>> div = soup.find("div")
    >>> prevElement()(div).name
    'p'
    """
    return lambda el: el.find_previous(tag)


def nextSibling(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    """
    Returns a function that finds the next sibling of a Tag.

    :param tag: Optional tag name to match
    :return: Function returning the next sibling Tag or None

    >>> soup = parse("<p>a</p><div>b</div>")
    >>> p = soup.find("p")
    >>> nextSibling()(p).name
    'div'
    """
    return lambda el: el.find_next_sibling(tag)


def prevSibling(tag: str | None = None) -> Callable[[Tag], Tag | None]:
    """
    Returns a function that finds the previous sibling of a Tag.

    :param tag: Optional tag name to match
    :return: Function returning the previous sibling Tag or None

    >>> soup = parse("<p>a</p><div>b</div>")
    >>> div = soup.find("div")
    >>> prevSibling()(div).name
    'p'
    """
    return lambda el: el.find_previous_sibling(tag)


# --- Extraction ---
def text(strip: bool = True) -> Callable[[Tag], str]:
    """
    Returns a function that extracts text from a Tag.

    :param strip: Whether to strip leading and trailing whitespace
    :return: Function returning the element's text

    >>> soup = parse("<p> hello </p>")
    >>> p = soup.find("p")
    >>> text()(p)
    'hello'
    >>> text(strip=False)(p)
    ' hello '
    """
    return lambda el: el.get_text(strip=strip)


def attr(name: str, default: Any = None) -> Callable[[Tag], Any]:
    """
    Returns a function that reads an attribute from a Tag.

    :param name: Attribute name
    :param default: Value returned when the attribute is missing
    :return: Function returning the attribute value or default

    >>> p = parse("<p id='7'>x</p>").find("p")
    >>> attr("id")(p)
    '7'
    >>> attr("missing")(p) is None
    True
    """
    return lambda el: el.get(name, default)


# --- List & Collection Helpers ---
def nth(index: int) -> Callable[[list[Any]], Any]:
    """
    Returns a function that returns the item at index, or None when out of range.

    Negative indices are supported.

    :param index: Position to retrieve
    :return: Function that returns the item or None

    >>> nth(0)(["a", "b"])
    'a'
    >>> nth(-1)(["a", "b"])
    'b'
    >>> nth(5)(["a", "b"]) is None
    True
    """
    return lambda items: (
        items[index] if -len(items) <= index < len(items)
        else None
    )
