from __future__ import annotations
import re
import unicodedata
from difflib import SequenceMatcher
from typing import Callable, TypeVar


T = TypeVar("T")

__all__ = [
    "trim",
    "numberPart",
    "patternSplit",
    "seqMatch",
    "strip",
    "lower",
    "upper",
    "removePrefix",
    "removeSuffix",
    "splitBy",
    "truncate",
    "getAfterLine",
    "reverse",
    "regexExtract",
    "replaceText",
    "splitTrim",
    "joinBy",
    "normalizeForm",
    "parseInt",
    "getAfterLineSecond",
    "addBefore",
    "deleteLinesContaining",
    "applyToLines",
    "regexReplace",
    "fuzzyRemove",
    "getTargetAfter",
    "printPass"
]


def printPass(s: str) -> str:
    """
    Prints the string and returns it unchanged.

    :param s: String to print
    :return: The same string

    >>> printPass("hello")
    hello
    'hello'
    """
    print(s)
    return s


def regexReplace(
        pattern: str, replacement: str, flags: int = 0
) -> Callable[[str], str]:
    """
    Returns a function that replaces all substrings matching the regex pattern
    with the given replacement string.

    :param pattern: Regex pattern to match
    :param replacement: Replacement string (can use \\1, \\g<name> for groups)
    :param flags: Optional regex flags (e.g., re.IGNORECASE)
    :return: A function that performs regex-based replacement

    >>> replace_digits = regexReplace(r'\\d+', '#')
    >>> replace_digits("abc123def")
    'abc#def'
    """
    compiled = re.compile(pattern, flags)

    def replacer(s: str) -> str:
        """Replace all regex matches in s."""
        return compiled.sub(replacement, s)

    return replacer


def strip(s: str) -> str:
    """
    Removes leading and trailing whitespace from the string.

    :param s: Input string
    :return: Stripped string

    >>> strip("  hello  ")
    'hello'
    """
    return s.strip()


def lower(s: str) -> str:
    """
    Converts the input string to lowercase.

    :param s: Input string
    :return: Lowercase version of the string

    >>> lower("HeLLo")
    'hello'
    """
    return s.lower()


def upper(s: str) -> str:
    """
    Converts the input string to uppercase.

    :param s: Input string
    :return: Uppercase version of the string

    >>> upper("hello")
    'HELLO'
    """
    return s.upper()


def removePrefix(t: str) -> Callable[[str], str]:
    """
    Returns a function that removes the specified prefix from a string.

    :param t: Prefix to remove
    :return: A function that removes the prefix from a given string

    >>> remove_http = removePrefix("http://")
    >>> remove_http("http://example.com")
    'example.com'
    """
    return lambda s: s.removeprefix(t)


def removeSuffix(t: str) -> Callable[[str], str]:
    """
    Returns a function that removes the specified suffix from a string.

    :param t: Suffix to remove
    :return: A function that removes the suffix from a given string

    >>> remove_ext = removeSuffix(".txt")
    >>> remove_ext("file.txt")
    'file'
    """
    return lambda s: s.removesuffix(t)


def splitBy(t: str) -> Callable[[str], list[str]]:
    """
    Returns a function that splits a string by the given delimiter.

    :param t: Delimiter to split on
    :return: A function that splits a string into a list of substrings

    >>> split_dash = splitBy("-")
    >>> split_dash("a-b-c")
    ['a', 'b', 'c']
    """
    return lambda s: s.split(t)


def truncate(n: int) -> Callable[[str], str]:
    """
    Returns a function that truncates a string to the first n characters.

    :param n: Maximum length of the returned string
    :return: A function that truncates a string to length n

    >>> truncate5 = truncate(5)
    >>> truncate5("abcdefg")
    'abcde'
    """

    return lambda s: s[:n] if len(s) >= n else s


def seqMatch(
        needle: str, hay: str, tol: float = 0.7, give_window: bool = True
) -> int | str | None:
    """
    Finds a fuzzy match of needle inside hay using SequenceMatcher.

    :param needle: Substring to search for
    :param hay: Text to search in
    :param tol: Minimum similarity ratio (0.0 to 1.0) to accept a match
    :param give_window: If True, return the matching window; otherwise return the end index
    :return: Matching window, end index of the match, or None if no match meets tol

    >>> seqMatch("abc", "xxabcxx")
    'abc'
    >>> seqMatch("abc", "xxabcxx", give_window=False)
    5
    >>> seqMatch("zzz", "abc") is None
    True
    """
    window: str
    sim: int | float
    for i in range(len(hay)-len(needle)+1):
        window = hay[i:i+len(needle)]
        sim = SequenceMatcher(None, window, needle).ratio()
        if sim < tol:
            continue
        if give_window:
            return window
        return i+len(needle)
    return None


def patternSplit(text: str, pattern: str, maxsplit: int = 0) -> list[str]:
    """
    Splits `text` by the full match of `pattern` where
    pattern can contain placeholders.

    If no placeholders, performs a plain split by the pattern string.

    Placeholders:
        {url}, {email}, {time}, {digit}, {punctuation},
        {float}, {int}, {string}, {number}

    :param text: Text to split
    :param pattern: Pattern string with placeholders as delimiters
    :param maxsplit: Maximum number of splits to do (0 means no limit)
    :return: List of split parts (text fragments around matched patterns)

    >>> patternSplit("Val @ 12.5% lmao", "Val @ {float}%", maxsplit=1)
    ['', ' lmao']
    """

    # Check if pattern contains placeholders
    if not re.search(r"\{\w+\}", pattern):
        # No placeholders, do normal split
        if pattern in text:
            return text.split(pattern, maxsplit)
        res = seqMatch(pattern, text)
        if res:
            return text.split(res, maxsplit)


    placeholder_patterns = {
        "url": r"https?://[^\s]+",
        "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "time": r"\d{2}:\d{2}(?::\d{2})?",
        "digit": r"\d",
        "punctuation": r"[.,;:!?]",
        "float": r"[+-]?\d+(?:\.\d+)?",
        "int": r"[+-]?\d+",
        "string": r"\S+",
        "number": r"[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?",
    }

    # Build regex pattern replacing placeholders with 
    #their full regex (non-capturing)

    regex_parts = []
    pos = 0
    for match in re.finditer(r"\{(\w+)\}", pattern):
        start, end = match.span()
        placeholder_name = match.group(1)

        # Literal text before placeholder (escaped)
        if pos < start:
            regex_parts.append(re.escape(pattern[pos:start]))

        # Replace placeholder with regex pattern, non-capturing group
        ph_pattern = placeholder_patterns.get(placeholder_name)
        if ph_pattern is None:
            # Unknown placeholder: treat literally
            regex_parts.append(re.escape(match.group(0)))
        else:
            regex_parts.append(f"(?:{ph_pattern})")

        pos = end

    # Literal text after last placeholder
    if pos < len(pattern):
        regex_parts.append(re.escape(pattern[pos:]))

    full_regex = "".join(regex_parts)

    # Use re.split to split by full matched pattern with maxsplit
    compiled = re.compile(full_regex)
    parts = compiled.split(text, maxsplit=maxsplit)

    return parts


def fuzzyRemove(target: str) -> Callable[[str], str]:
    """
    Returns a function that removes target from a string, using fuzzy matching as a fallback.

    :param target: Substring to remove
    :return: Function that removes the target from its input

    >>> fuzzyRemove("abc")("xxabcxx")
    'xxxx'
    >>> fuzzyRemove("abcd")("abcxx")
    'x'
    """
    def fuzz(content: str) -> str:
        """Remove target from content, falling back to a fuzzy match position."""
        if target in content:
            return content.replace(target, "", 1)

        res: int = seqMatch(target, content, give_window=False)
        if res:
            return content[res:]

        return content.replace(target, "", 1)

    return fuzz


def getTargetAfter(target: str) -> Callable[[str], str]:
    """
    Returns a function that extracts the portion of the line after the first occurrence
    of the given substring, on the same line where it appears.

    :param target: The substring to search for within each line.
    :return: A function that returns the portion of the first matching line after `target`.

    >>> text = "Name: John\\nRole: Programmer\\nCompany: Solo Tech"
    >>> getTargetAfter("Role: ")(text)
    'Programmer'
    """
    def extractor(text: str) -> str:
        """Return text after target on the first line containing it."""
        for line in text.splitlines():
            if target in line:
                return line.split(target, 1)[1].strip()
        return ""
    return extractor


def getAfterLine(substring: str) -> Callable[[str], str]:
    """
    Returns a function that extracts the first non-empty
    line immediately after the first occurrence
    of the given substring, skipping any number of empty
    or whitespace-only lines.

    :param substring: The substring to search for
    :return: A function that returns the first non-empty line after `substring`

    >>> text = "Account No:\\n\\n7746887"
    >>> getAfterLine("Account No:")(text)
    '7746887'
    """
    def extractor(s: str) -> str:
        """Return the first non-empty line after the first occurrence of substring."""
        parts = patternSplit(s, substring, 1)
        if len(parts) < 2:
            return ""
        after = parts[1]
        for line in after.splitlines()[1:]:
            if line.strip():
                return line.strip()
        return ""
    return extractor


def getAfterLineSecond(substring: str) -> Callable[[str], str]:
    """
    Returns a function that extracts the first non-empty
    line immediately after the
    SECOND occurrence of the given substring, skipping
    empty or whitespace-only lines.

    :param substring: The substring to search for
    :return: A function that returns the first non-empty
    line after the second occurrence

    >>> text = "Account No:\\n\\n111\\nAccount No:\\n\\n7746887"
    >>> getAfterLineSecond("Account No:")(text)
    '7746887'
    """
    def extractor(s: str) -> str:
        """Return the first non-empty line after the second occurrence of substring."""
        parts = patternSplit(s, substring, maxsplit=2)
        if len(parts) < 3:
            return ""
        after = parts[2]
        for line in after.splitlines():
            if line.strip():
                return line.strip()
        return ""
    return extractor


def reverse(s: str) -> str:
    """
    Returns the input string reversed.

    :param s: Input string
    :return: Reversed string

    >>> reverse("hello")
    'olleh'
    """
    return s[::-1]


def regexExtract(pattern: str, group: int = 0) -> Callable[[str], str | None]:
    """
    Extracts a regex match group from the string or returns None if no match.

    :param pattern: Regex pattern to search
    :param group: Capture group to return (default 0 = entire match)
    :return: Function that extracts group from a string

    >>> extract_email = regexExtract(r'\\b[\\w.%+-]+@[\\w.-]+\\.[a-zA-Z]{2,}\\b')
    >>> extract_email("Contact: test@example.com for info")
    'test@example.com'
    >>> regexExtract(r'foo')( "bar" ) is None
    True
    """
    compiled = re.compile(pattern)

    def extractor(s: str) -> str | None:
        """Return the requested group of the first regex match, or None."""
        match = compiled.search(s)
        return match.group(group) if match else None

    return extractor


def replaceText(old: str, new: str, count: int = -1) -> Callable[[str], str]:
    """
    Returns a function that replaces occurrences of 'old' with 'new' in a string.

    :param old: Substring to replace
    :param new: Replacement substring
    :param count: Maximum replacements (0 means replace all)
    :return: Function performing the replacement

    >>> replace_spaces = replaceText(" ", "_")
    >>> replace_spaces("a b c")
    'a_b_c'
    >>> replaceText("a", "o", 1)("banana")
    'bonana'
    """
    def replacer(s: str) -> str:
        """Replace old with new in s."""
        return s.replace(old, new, count)
    return replacer


def splitTrim(delim: str) -> Callable[[str], list[str]]:
    """
    Splits a string by the delimiter and trims whitespace from each part.

    :param delim: Delimiter to split by
    :return: Function that splits and trims a string

    >>> split_trim_comma = splitTrim(",")
    >>> split_trim_comma(" a , b ,  c ")
    ['a', 'b', 'c']
    """
    def splitter(s: str) -> list[str]:
        """Split s by delim and strip whitespace from each part."""
        return [part.strip() for part in s.split(delim)]
    return splitter


def trim(n: int) -> Callable[[str], str]:
    """
    Returns a function that removes the first n characters from a string.

    :param n: Number of leading characters to remove
    :return: Function that drops the first n characters

    >>> trim(2)("abcdef")
    'cdef'
    """
    def trimmer(s: str) -> str:
        """Return s with the first n characters removed."""
        return s[n:]
    return trimmer


def joinBy(delim: str) -> Callable[[list[str]], str]:
    """
    Returns a function that joins a list of strings using the given delimiter.

    :param delim: Delimiter string
    :return: Function that joins list elements

    >>> join_dash = joinBy("-")
    >>> join_dash(["a", "b", "c"])
    'a-b-c'
    """
    return lambda lst: delim.join(lst)


def normalizeForm(form: str = "NFC") -> Callable[[str], str]:
    """
    Returns a function that normalizes a Unicode string to the given form.

    :param form: Normalization form (NFC, NFD, NFKC, NFKD)
    :return: Function that normalizes strings

    >>> normalize = normalizeForm("NFD")
    >>> normalize("Café") == "Cafe\\u0301"
    True
    """
    def normalizer(s: str) -> str:
        """Normalize s to the configured Unicode form."""
        return unicodedata.normalize(form, s)
    return normalizer


def parseInt(default: int = 0) -> Callable[[str], int]:
    """
    Returns a function that parses an int from a string or returns a default on failure.

    :param default: Default int value if parsing fails
    :return: Function parsing int

    >>> parseInt()( "123" )
    123
    >>> parseInt(-1)( "abc" )
    -1
    """
    def parser(s: str) -> int:
        """Parse s as an int, falling back to default on ValueError."""
        try:
            return int(s)
        except ValueError:
            return default
    return parser


def addBefore(keys: list[str], prefix: str) -> Callable[[str], str]:
    """
    Returns a function that inserts a prefix before the first occurrence of any given substring
    (even if it's mid-line).

    :param keys: List of substrings to match
    :param prefix: The prefix to insert before the substring
    :return: Function that modifies the text

    >>> fn = addBefore(["Account No:", "Total:"], "\\n")
    >>> text = "Start Account No: 123\\nAnother line Total: $5.00"
    >>> fn(text)
    'Start \\nAccount No: 123\\nAnother line \\nTotal: $5.00'
    """
    def inserter(s: str) -> str:
        """Insert prefix before every configured key in s."""
        for key in keys:
            if key in s:
                s = s.replace(key, prefix + key)
        return s
    return inserter


def deleteLinesContaining(keys: list[str]) -> Callable[[str], str]:
    """
    Returns a function that deletes lines from a string if they contain any of the specified substrings.

    :param keys: List of substrings to match against each line
    :return: Function that removes matching lines

    >>> fn = deleteLinesContaining(["Account No:", "Total:"])
    >>> text = "Start\\nAccount No: 123\\nMiddle\\nTotal: $5.00\\nEnd"
    >>> print(fn(text))
    Start
    Middle
    End
    """
    def deleter(s: str) -> str:
        """Remove lines containing any configured key."""
        nonlocal keys
        return "\n".join(
            line for line in s.splitlines()
            if not any(key in line for key in keys)
        )
    return deleter


def applyToLines(operators: list[Callable[[str], str]]) -> Callable[[str], str]:
    """
    Returns a function that applies a sequence of operators to each line in the text.

    :param operators: List of functions that each take a string and return a string
    :return: Function that applies all operators to every line

    >>> ops = [str.strip, str.upper]
    >>> fn = applyToLines(ops)
    >>> text = "  hello  \\n  world  "
    >>> print(fn(text))
    HELLO
    WORLD
    """
    def transformer(s: str) -> str:
        """Apply every operator to every line of s."""
        lines = s.splitlines()
        transformed = []
        for line in lines:
            for op in operators:
                line = op(line)
            transformed.append(line)
        return "\n".join(transformed)
    return transformer


def numberPart(s: str) -> str:
    """
    Extracts the first number (including an optional decimal part) from a string.

    :param s: Input string
    :return: The first numeric substring found

    >>> numberPart("abc12.5xyz")
    '12.5'
    >>> numberPart("total 42 items")
    '42'
    """
    return re.findall(r'\d+\.?\d*', s)[0]


