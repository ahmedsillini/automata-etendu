"""Algebras of regular expressions used by the conversions of automata."""

from typing import Optional

from ..utils.regex_text import EMPTY_SET, concat, star, union
from .regex import Concat, Epsilon, Regex, Star, Union, parse_regex


class TextAlgebra:
    """Expressions as texts, in the verbose style of ``to_regex``.

    None is the empty set and the empty string is the empty word. A union
    is written between parentheses and a star of more than one character is
    parenthesised, so every step stays visible.
    """

    @staticmethod
    def label(text: str) -> str:
        """Return the element for the expression written ``text``.

        Parameters
        ----------
        text : str
            A regular expression text (the empty string is the empty word).

        Returns
        -------
        str
            The same text.

        Complexity
        ----------
        O(1)

        References
        ----------
        None (implementation convenience).
        """
        return text

    @staticmethod
    def union(left: Optional[str], right: Optional[str]) -> Optional[str]:
        """Return the union of two elements.

        Parameters
        ----------
        left : str or None
            The first element.
        right : str or None
            The second element.

        Returns
        -------
        str or None
            The union, written between parentheses.

        Complexity
        ----------
        O(|left| + |right|)

        References
        ----------
        None (implementation convenience).
        """
        return union(left, right)

    @staticmethod
    def concat(left: Optional[str], right: Optional[str]) -> Optional[str]:
        """Return the concatenation of two elements.

        Parameters
        ----------
        left : str or None
            The first element.
        right : str or None
            The second element.

        Returns
        -------
        str or None
            The concatenation (None if one element is None).

        Complexity
        ----------
        O(|left| + |right|)

        References
        ----------
        None (implementation convenience).
        """
        return concat(left, right)

    @staticmethod
    def star(value: Optional[str]) -> str:
        """Return the Kleene star of an element.

        Parameters
        ----------
        value : str or None
            The element.

        Returns
        -------
        str
            The star (the empty word for None or the empty word).

        Complexity
        ----------
        O(|value|)

        References
        ----------
        None (implementation convenience).
        """
        return star(value)

    @staticmethod
    def render(value: Optional[str]) -> str:
        """Return the text of a result.

        Parameters
        ----------
        value : str or None
            A result of the algebra.

        Returns
        -------
        str
            The text; the empty set and the empty word are written
            explicitly.

        Complexity
        ----------
        O(1)

        References
        ----------
        None (implementation convenience).
        """
        if value is None:
            return EMPTY_SET
        return value or "()"


class TreeAlgebra:
    """Expressions as syntax trees, simplified without sorting the unions.

    None is the empty set. Every operation simplifies its result with
    ``Regex.simplify(sort=False)``: neutral and absorbing elements
    disappear, stars of stars and duplicated terms are removed, and the
    terms of a union keep the order in which they were built.
    """

    @staticmethod
    def label(text: str) -> Regex:
        """Return the element for the expression written ``text``.

        Parameters
        ----------
        text : str
            A regular expression text (the empty string is the empty word).

        Returns
        -------
        Regex
            The syntax tree of the text.

        Complexity
        ----------
        O(|text|)

        References
        ----------
        None (implementation convenience).
        """
        return parse_regex(text)

    @staticmethod
    def union(
        left: Optional[Regex], right: Optional[Regex]
    ) -> Optional[Regex]:
        """Return the union of two elements.

        Parameters
        ----------
        left : Regex or None
            The first element.
        right : Regex or None
            The second element.

        Returns
        -------
        Regex or None
            The simplified union, the terms in their order of building.

        Complexity
        ----------
        O(size of the expressions)

        References
        ----------
        None (implementation convenience).
        """
        if left is None:
            return right
        if right is None:
            return left
        return Union(left, right).simplify(sort=False)

    @staticmethod
    def concat(
        left: Optional[Regex], right: Optional[Regex]
    ) -> Optional[Regex]:
        """Return the concatenation of two elements.

        Parameters
        ----------
        left : Regex or None
            The first element.
        right : Regex or None
            The second element.

        Returns
        -------
        Regex or None
            The simplified concatenation (None if one element is None).

        Complexity
        ----------
        O(size of the expressions)

        References
        ----------
        None (implementation convenience).
        """
        if left is None or right is None:
            return None
        return Concat(left, right).simplify(sort=False)

    @staticmethod
    def star(value: Optional[Regex]) -> Regex:
        """Return the Kleene star of an element.

        Parameters
        ----------
        value : Regex or None
            The element.

        Returns
        -------
        Regex
            The simplified star (the empty word for None).

        Complexity
        ----------
        O(size of the expression)

        References
        ----------
        None (implementation convenience).
        """
        if value is None:
            return Epsilon()
        return Star(value).simplify(sort=False)

    @staticmethod
    def render(value: Optional[Regex]) -> str:
        """Return the text of a result, with the fewest parentheses.

        Parameters
        ----------
        value : Regex or None
            A result of the algebra.

        Returns
        -------
        str
            The text; the empty set is written explicitly.

        Complexity
        ----------
        O(size of the expression)

        References
        ----------
        None (implementation convenience).
        """
        if value is None:
            return EMPTY_SET
        return str(value)
