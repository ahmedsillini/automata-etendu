"""Module accessibility: defines AccessibilityMixin."""

from typing import Any, FrozenSet


class AccessibilityMixin:
    """Accessible, coaccessible and useful states; trimming.

    Depends on ``GraphMixin``, ``TraversalMixin`` and
    ``SubautomatonMixin``. Every method returns a new object and never
    modifies ``self``.
    """

    __slots__ = ()

    def reachable_states(self, state: Any) -> FrozenSet[Any]:
        """Return the states reachable from ``state`` (itself included).

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        frozenset
            States reachable by a path of length 0 or more.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        self._check_state(state)
        return frozenset(self._bfs_order([state], self._successor_map()))

    def accessible_states(self) -> FrozenSet[Any]:
        """Return the states reachable from the initial state.

        Parameters
        ----------
        None

        Returns
        -------
        frozenset
            The accessible states.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.reachable_states(self.initial_state)

    def is_accessible(self, state: Any) -> bool:
        """Tell whether ``state`` is reachable from the initial state.

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        bool
            True if ``state`` is accessible.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        self._check_state(state)
        return state in self.accessible_states()

    def coaccessible_states(self) -> FrozenSet[Any]:
        """Return the states from which a final state can be reached.

        A breadth-first search over the predecessor map, started from the
        final states, is a search in the reversed automaton.

        Parameters
        ----------
        None

        Returns
        -------
        frozenset
            The coaccessible states (the final states included).

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return frozenset(
            self._bfs_order(self._final_states(), self._predecessor_map())
        )

    def is_coaccessible(self, state: Any) -> bool:
        """Tell whether a final state can be reached from ``state``.

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        bool
            True if ``state`` is coaccessible.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        self._check_state(state)
        return state in self.coaccessible_states()

    def useful_states(self) -> FrozenSet[Any]:
        """Return the states that are both accessible and coaccessible.

        Parameters
        ----------
        None

        Returns
        -------
        frozenset
            Accessible states intersected with coaccessible states.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.accessible_states() & self.coaccessible_states()

    def is_trim(self) -> bool:
        """Tell whether every state is useful.

        An automaton whose language is empty is never trim (its initial
        state is not useful).

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if all states are accessible and coaccessible.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.useful_states() == frozenset(self.states)

    def trim(self):
        """Return the automaton restricted to its useful states.

        The language is unchanged. When the language is empty no state is
        useful; the result then keeps only the states a well-formed
        automaton cannot lose (the initial state, plus the final state of
        a GNFA).

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedFA
            A new automaton of the same class; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        keep = self.useful_states() | self._structural_states()
        return self.induced_subautomaton(keep)
