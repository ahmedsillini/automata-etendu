"""Module regex_optimum: defines RegexOptimumMixin."""

import itertools
import math
from typing import Any, Callable, List

from ...regex.algebra import TreeAlgebra
from ...utils.ordering import sorted_states, state_key


class RegexOptimumMixin:
    """Shorter regular expressions, from several orders of resolution.

    Both methods try several orders, build the expression with syntax
    trees that are simplified without sorting the unions, and keep the
    shortest text (the first one in case of a tie). There is no guarantee
    that the result is the shortest expression of the language. Depends on
    ``RegexMixin`` and ``ArdenMixin``.
    """

    __slots__ = ()

    def _candidate_orders(self, max_orders: int) -> List[List[Any]]:
        """Orders of the states to try.

        Every permutation (in lexicographic order) when there are at most
        ``max_orders`` of them, otherwise four orders: the sorted one, its
        reverse, and the states by increasing and by decreasing number of
        edges.
        """
        if max_orders < 1:
            raise ValueError("max_orders must be at least 1")
        states = sorted_states(self.states)
        if math.factorial(len(states)) <= max_orders:
            return [list(order) for order in itertools.permutations(states)]
        degree = {state: 0 for state in states}
        for source, target, _symbol in self._labelled_edges():
            degree[source] += 1
            degree[target] += 1
        by_degree = sorted(
            states, key=lambda state: (degree[state], state_key(state))
        )
        unique: List[List[Any]] = []
        for order in (states, states[::-1], by_degree, by_degree[::-1]):
            if order not in unique:
                unique.append(order)
        return unique

    def _shortest(
        self, max_orders: int, build: Callable[[List[Any]], str]
    ) -> str:
        """Shortest text given by ``build`` over the candidate orders."""
        best = None
        for order in self._candidate_orders(max_orders):
            text = build(order)
            if best is None or len(text) < len(best):
                best = text
        return best

    def to_regex_optimum(self, max_orders: int = 120) -> str:
        """Return a short regular expression, by state elimination.

        The elimination of ``to_regex`` is run for several orders of the
        states, on syntax trees simplified without sorting the unions
        (neutral elements, duplicates and stars of stars disappear and the
        parentheses are the necessary ones). The shortest result wins; the
        first one in case of a tie.

        Parameters
        ----------
        max_orders : int, optional
            Every order of the states is tried when there are at most
            ``max_orders`` of them (up to 5 states with the default 120);
            otherwise four orders are tried. Default 120.

        Returns
        -------
        str
            The regular expression (the empty-set character for the empty
            language, "()" for the language of the empty word).

        Raises
        ------
        ValueError
            If ``max_orders`` is less than 1.

        Complexity
        ----------
        O(number of orders * |Q|^3) operations on expressions.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (conversion by state elimination).
        """
        return self._shortest(
            max_orders, lambda order: self._eliminate(order, TreeAlgebra)
        )

    def to_regex_arden_optimum(self, max_orders: int = 120) -> str:
        """Return a short regular expression, by Arden's lemma.

        The system of equations is solved for several orders of the
        variables, on syntax trees simplified without sorting the unions.
        The shortest result wins; the first one in case of a tie.

        Parameters
        ----------
        max_orders : int, optional
            Every order of the states is tried when there are at most
            ``max_orders`` of them (up to 5 states with the default 120);
            otherwise four orders are tried. Default 120.

        Returns
        -------
        str
            The regular expression (the empty-set character for the empty
            language, "()" for the language of the empty word).

        Raises
        ------
        ValueError
            If ``max_orders`` is less than 1.

        Complexity
        ----------
        O(number of orders * |Q|^3) operations on expressions.

        References
        ----------
        Arden, D. N. (1961). Delayed-logic and finite-state machines.
        """

        def build(order: List[Any]) -> str:
            values = self.equation_system(order).solve(algebra=TreeAlgebra)
            return TreeAlgebra.render(values[self.initial_state])

        return self._shortest(max_orders, build)
