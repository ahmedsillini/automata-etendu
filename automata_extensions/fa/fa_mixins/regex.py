"""Module regex: defines RegexMixin."""

from typing import Any, Iterable, List, Optional, Tuple

from ...regex.algebra import TextAlgebra
from ...utils.ordering import sorted_states, state_key
from ...utils.regex_text import symbol_text


class RegexMixin:
    """Automaton to regular expression by state elimination (items 39, 53).

    Meant for DFAs and NFAs. The result is a string in the syntax of
    automata-lib: the union is parenthesised, epsilon is written "()" and
    the empty language with the empty-set character. The text is
    deliberately verbose, so that every step can be followed. The
    elimination itself (``_eliminate``) is written once for any algebra of
    expressions (see ``automata_extensions.regex.algebra``); it is also
    used by ``RegexOptimumMixin``.
    """

    __slots__ = ()

    def _sorted_edges(self) -> List[Tuple[Any, Any, Any]]:
        """Labelled edges in a deterministic order."""
        return sorted(
            self._labelled_edges(),
            key=lambda edge: (
                state_key(edge[0]),
                state_key(edge[1]),
                str(edge[2]),
            ),
        )

    def _elimination_order(self, order: Optional[Iterable[Any]]) -> List[Any]:
        """Check an order of the states (lexicographic by default)."""
        states = sorted_states(self.states)
        if order is None:
            return states
        chosen = list(order)
        if len(chosen) != len(states) or set(chosen) != set(self.states):
            raise ValueError("order must list every state exactly once")
        return chosen

    def _eliminate(self, order: List[Any], algebra: Any) -> str:
        """State elimination in ``order``, with the given algebra."""
        start, accept = object(), object()
        edges = {}

        def put(source: Any, target: Any, label: Any) -> None:
            edges[(source, target)] = algebra.union(
                edges.get((source, target)), label
            )

        put(start, self.initial_state, algebra.label(""))
        for source, target, symbol in self._sorted_edges():
            put(source, target, algebra.label(symbol_text(symbol)))
        for final in sorted_states(self._final_states()):
            put(final, accept, algebra.label(""))
        for state in order:
            loop = algebra.star(edges.pop((state, state), None))
            incoming = [
                (source, label)
                for (source, target), label in edges.items()
                if target == state
            ]
            outgoing = [
                (target, label)
                for (source, target), label in edges.items()
                if source == state
            ]
            for source, into in incoming:
                for target, out in outgoing:
                    put(
                        source,
                        target,
                        algebra.concat(algebra.concat(into, loop), out),
                    )
            for source, _label in incoming:
                del edges[(source, state)]
            for target, _label in outgoing:
                del edges[(state, target)]
        return algebra.render(edges.get((start, accept)))

    def to_regex(self, order: Optional[Iterable[Any]] = None) -> str:
        """Return a regular expression of the language, by state elimination.

        The automaton is first normalised: a new start node has an epsilon
        edge to the initial state and every final state has an epsilon edge
        to a new accept node. The states are then eliminated one by one:
        eliminating k replaces every path p -> k -> s by an edge p -> s
        labelled R(p,k) R(k,k)* R(k,s), united with the old label of p -> s.
        The label of the edge from the start node to the accept node is the
        result. Parallel edges are united in the order of the symbols.

        Parameters
        ----------
        order : Iterable, optional
            The order in which the states are eliminated; each state must
            appear exactly once. Default: the order of ``sorted_states``.

        Returns
        -------
        str
            The regular expression (the empty-set character for the empty
            language, "()" for the language of the empty word).

        Raises
        ------
        ValueError
            If ``order`` is not a permutation of the states.

        Complexity
        ----------
        O(|Q|^3) operations on expressions, whose size may grow
        exponentially.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (conversion by state elimination).
        """
        return self._eliminate(self._elimination_order(order), TextAlgebra)
