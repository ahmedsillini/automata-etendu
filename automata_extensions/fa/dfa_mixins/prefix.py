"""Module prefix: defines PrefixMixin."""


class PrefixMixin:
    """Prefix-closed languages of a DFA (items 27, 28).

    Valid for a DFA only: with non-determinism a non-final state may be
    reached by a prefix that another path accepts.
    """

    __slots__ = ()

    def is_prefix_closed(self) -> bool:
        """Tell whether every prefix of an accepted word is accepted.

        This holds iff every useful state is final. The empty language is
        prefix-closed.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the language is prefix-closed.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.useful_states() <= frozenset(self.final_states)

    def prefix_closed_sublanguage(self):
        """Return a DFA for the largest prefix-closed sublanguage.

        A word is kept iff all its prefixes are accepted, that is iff its
        run only visits final states. The result keeps the final states
        reachable from the initial state through final states, and drops
        every other transition. If the initial state is not final, the
        sublanguage is empty and only the initial state is kept.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedDFA
            A new (possibly partial) DFA; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        finals = frozenset(self.final_states)
        if self.initial_state not in finals:
            return self.induced_subautomaton({self.initial_state})
        successors = self._successor_map()
        neighbours = {state: successors[state] & finals for state in finals}
        keep = self._bfs_order([self.initial_state], neighbours)
        return self.induced_subautomaton(keep)
