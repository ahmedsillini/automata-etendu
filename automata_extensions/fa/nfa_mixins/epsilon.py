"""Module epsilon: defines EpsilonMixin."""

from typing import Any, Dict, FrozenSet, Iterable


class EpsilonMixin:
    """Epsilon-closures of an NFA (item 34).

    Depends on ``GraphMixin`` and ``TraversalMixin``. The epsilon symbol
    is the empty string, as in automata-lib.
    """

    __slots__ = ()

    def _epsilon_map(self) -> Dict[Any, FrozenSet[Any]]:
        """Map every state to the targets of its epsilon-transitions."""
        return {
            state: frozenset(self.transitions.get(state, {}).get("", ()))
            for state in self.states
        }

    def _move_closure(
        self, states: Iterable[Any], symbol: str
    ) -> FrozenSet[Any]:
        """States reached from ``states`` by one symbol, then epsilon moves."""
        moved = set()
        for state in states:
            moved |= self.transitions.get(state, {}).get(symbol, frozenset())
        return self.epsilon_closure_of_set(moved)

    def epsilon_closure(self, state: Any) -> FrozenSet[Any]:
        """Return the states reachable from ``state`` by epsilon-moves only.

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        frozenset
            The closure, which contains ``state`` itself.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        self._check_state(state)
        return frozenset(self._bfs_order([state], self._epsilon_map()))

    def epsilon_closure_of_set(self, states: Iterable[Any]) -> FrozenSet[Any]:
        """Return the union of the epsilon-closures of ``states``.

        Parameters
        ----------
        states : Iterable[Any]
            States of the automaton (possibly none).

        Returns
        -------
        frozenset
            The closure of the set (empty for an empty set).

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        starts = frozenset(states)
        for state in starts:
            self._check_state(state)
        return frozenset(self._bfs_order(starts, self._epsilon_map()))
