"""Text helpers for the regular expressions written by to_regex."""

from typing import Optional

EMPTY_SET = "\u2205"
SYNTAX = frozenset("|*+?()\\")


def _library_reserved() -> frozenset:
    """Reserved characters of the automata-lib regex syntax, if known."""
    try:
        from automata.regex.regex import RESERVED_CHARACTERS

        return frozenset(RESERVED_CHARACTERS)
    except (ImportError, TypeError):
        return frozenset()


# Characters that automata-lib treats as operators and that the parser of
# this package does not translate: the regex is then left to automata-lib.
OTHER_RESERVED = (
    (frozenset("&.^{}") | _library_reserved()) - SYNTAX - {EMPTY_SET}
)
RESERVED = SYNTAX | OTHER_RESERVED | {EMPTY_SET}


def symbol_text(symbol: str) -> str:
    """Return a symbol as regex text, escaped if it is an operator.

    Parameters
    ----------
    symbol : str
        An input symbol, or the empty string for epsilon.

    Returns
    -------
    str
        The text of the symbol: ``""`` for epsilon, a backslash followed
        by the character when it is reserved, the symbol otherwise.

    Complexity
    ----------
    O(1)

    References
    ----------
    None (implementation convenience).
    """
    if len(symbol) == 1 and symbol in RESERVED:
        return "\\" + symbol
    return symbol


def union(left: Optional[str], right: Optional[str]) -> Optional[str]:
    """Union of two labels. None is the empty set, "" is epsilon.

    A union is always parenthesised and epsilon is written "()" in it.

    Parameters
    ----------
    left : str or None
        The first label.
    right : str or None
        The second label.

    Returns
    -------
    str or None
        The label of the union (the other label when one is None).

    Complexity
    ----------
    O(|left| + |right|)

    References
    ----------
    None (implementation convenience).
    """
    if left is None:
        return right
    if right is None:
        return left
    return "(%s|%s)" % (left or "()", right or "()")


def concat(left: Optional[str], right: Optional[str]) -> Optional[str]:
    """Concatenation of two labels (epsilon is the identity).

    Parameters
    ----------
    left : str or None
        The first label.
    right : str or None
        The second label.

    Returns
    -------
    str or None
        The label of the concatenation (None if one label is None).

    Complexity
    ----------
    O(|left| + |right|)

    References
    ----------
    None (implementation convenience).
    """
    if left is None or right is None:
        return None
    if left == "":
        return right
    if right == "":
        return left
    return left + right


def star(label: Optional[str]) -> str:
    """Kleene star of a label (the star of None or epsilon is epsilon).

    Parameters
    ----------
    label : str or None
        The label.

    Returns
    -------
    str
        The label of the star: a single character gets a star, a longer
        label is parenthesised first.

    Complexity
    ----------
    O(|label|)

    References
    ----------
    None (implementation convenience).
    """
    if label is None or label == "":
        return ""
    if len(label) == 1:
        return label + "*"
    return "(%s)*" % label
