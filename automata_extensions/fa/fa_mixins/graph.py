"""Module graph: defines GraphMixin."""

from typing import Any, Dict, FrozenSet, List, Tuple


class GraphMixin:
    """Transition graph of an automaton, seen as a plain directed graph.

    Symbols are ignored, except by ``_labelled_edges``. Epsilon
    transitions of an NFA are ordinary edges. Helpers whose name starts
    with an underscore are shared by the other mixins.
    """

    __slots__ = ()

    def _final_states(self) -> FrozenSet[Any]:
        """Return the final states (the GNFA class overrides this hook)."""
        return frozenset(self.final_states)

    def _check_state(self, state: Any) -> None:
        """Raise ValueError if ``state`` is not a state of the automaton."""
        if state not in self.states:
            raise ValueError("unknown state: %r" % (state,))

    def _labelled_edges(self) -> List[Tuple[Any, Any, Any]]:
        """Return every transition as a triple (source, target, symbol)."""
        return list(self.iter_transitions())

    def _successor_map(self) -> Dict[Any, FrozenSet[Any]]:
        """Map every state to the set of its direct successors."""
        found: Dict[Any, set] = {state: set() for state in self.states}
        for source, target, _symbol in self._labelled_edges():
            found[source].add(target)
        return {state: frozenset(items) for state, items in found.items()}

    def _predecessor_map(self) -> Dict[Any, FrozenSet[Any]]:
        """Map every state to the set of its direct predecessors."""
        found: Dict[Any, set] = {state: set() for state in self.states}
        for source, target, _symbol in self._labelled_edges():
            found[target].add(source)
        return {state: frozenset(items) for state, items in found.items()}

    def successors_graph(self, state: Any) -> FrozenSet[Any]:
        """Return the states reachable from ``state`` in exactly one step.

        The symbol read is ignored. The suffix ``_graph`` avoids
        overwriting automata-lib ``DFA.successors`` (which works on words).

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        frozenset
            Direct successors of ``state`` (``state`` itself for a loop).

        Complexity
        ----------
        O(|Q| + |E|) to build the graph.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        self._check_state(state)
        return self._successor_map()[state]

    def predecessors_graph(self, state: Any) -> FrozenSet[Any]:
        """Return the states that reach ``state`` in exactly one step.

        The suffix ``_graph`` avoids overwriting automata-lib
        ``DFA.predecessors`` (which works on words).

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        frozenset
            Direct predecessors of ``state`` (itself for a loop).

        Complexity
        ----------
        O(|Q| + |E|) to build the reversed graph.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        self._check_state(state)
        return self._predecessor_map()[state]
