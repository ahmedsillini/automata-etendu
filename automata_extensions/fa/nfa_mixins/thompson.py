"""Module thompson: defines ThompsonMixin."""

from typing import AbstractSet, Optional

from ...regex.regex import (
    Concat,
    Empty,
    Epsilon,
    Star,
    Symbol,
    Union,
    UnsupportedRegexOperator,
    parse_regex,
)
from ...utils.construction import nfa_from_rows


class _Builder:
    """Thompson's construction on a syntax tree.

    Every fragment has one start state and one accept state. States are
    the integers 0, 1, 2, ... in the order of creation.
    """

    def __init__(self) -> None:
        self.rows = {}
        self.counter = 0

    def new_state(self) -> int:
        number = self.counter
        self.counter += 1
        self.rows[number] = {}
        return number

    def edge(self, source: int, symbol: str, target: int) -> None:
        self.rows[source].setdefault(symbol, set()).add(target)

    def build(self, node):
        """Return the (start, accept) states of the fragment of ``node``."""
        if isinstance(node, Empty):
            return self.new_state(), self.new_state()
        if isinstance(node, Epsilon):
            start, accept = self.new_state(), self.new_state()
            self.edge(start, "", accept)
            return start, accept
        if isinstance(node, Symbol):
            start, accept = self.new_state(), self.new_state()
            self.edge(start, node.char, accept)
            return start, accept
        if isinstance(node, Union):
            first = self.build(node.left)
            second = self.build(node.right)
            start, accept = self.new_state(), self.new_state()
            self.edge(start, "", first[0])
            self.edge(start, "", second[0])
            self.edge(first[1], "", accept)
            self.edge(second[1], "", accept)
            return start, accept
        if isinstance(node, Concat):
            first = self.build(node.left)
            second = self.build(node.right)
            self.edge(first[1], "", second[0])
            return first[0], second[1]
        if isinstance(node, Star):
            inner = self.build(node.inner)
            start, accept = self.new_state(), self.new_state()
            self.edge(start, "", inner[0])
            self.edge(start, "", accept)
            self.edge(inner[1], "", inner[0])
            self.edge(inner[1], "", accept)
            return start, accept
        raise TypeError("not a regular expression node: %r" % (node,))


class ThompsonMixin:
    """Regular expression to NFA by Thompson's construction (item 51).

    It replaces ``NFA.from_regex`` of automata-lib (same signature). A
    regex that uses an operator this package does not translate (``&``,
    ``.``, ``^``, ``{``, ``}``, ...) is left to automata-lib.
    """

    __slots__ = ()

    @classmethod
    def from_regex(
        cls, regex: str, *, input_symbols: Optional[AbstractSet[str]] = None
    ):
        """Return an NFA for a regular expression, by Thompson's construction.

        The expression is parsed into a tree, then each operator adds its
        own epsilon-transitions: a union and a star add a new start and a
        new accept state, a concatenation links the accept state of the
        first fragment to the start state of the second. The result has one
        final state without outgoing transition and an initial state
        without incoming transition; its states are the integers 0, 1, ...

        Parameters
        ----------
        regex : str
            The regular expression (see ``parse_regex``).
        input_symbols : AbstractSet[str], optional
            The alphabet. Default: the symbols of the expression.

        Returns
        -------
        ExtendedNFA
            A new NFA.

        Raises
        ------
        RegexSyntaxError
            If the expression is not well formed.

        Complexity
        ----------
        O(|regex|) states and transitions.

        References
        ----------
        Thompson, K. (1968). Regular expression search algorithm.
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        try:
            tree = parse_regex(regex)
        except UnsupportedRegexOperator:
            return super().from_regex(regex, input_symbols=input_symbols)
        builder = _Builder()
        start, accept = builder.build(tree)
        if input_symbols is None:
            alphabet = tree.symbols()
        else:
            alphabet = frozenset(input_symbols)
        return nfa_from_rows(builder.rows, alphabet, start, {accept})
