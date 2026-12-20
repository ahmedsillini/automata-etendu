"""Module brzozowski: defines BrzozowskiMixin."""

from ...utils.construction import subset_construction


class BrzozowskiMixin:
    """Brzozowski's minimisation (item 50).

    Depends on ``GraphMixin`` and ``TraversalMixin``.
    """

    __slots__ = ()

    def _reverse_determinize(self):
        """Subset construction of the reversed automaton.

        The construction starts from the set of final states of ``self``
        (the closure of this set when epsilon-transitions exist), so no
        extra initial state is introduced: an extra state would split
        equivalent subsets and break the minimality of the result. A
        subset is final iff it contains the initial state of ``self``.
        """
        from ..dfa import ExtendedDFA

        moves = {}
        epsilon = {state: set() for state in self.states}
        for source, target, symbol in self._labelled_edges():
            if symbol == "":
                epsilon[target].add(source)
            else:
                moves.setdefault(symbol, {}).setdefault(
                    target, set()
                ).add(source)
        closure = {state: frozenset(items) for state, items in epsilon.items()}

        def close(states):
            return frozenset(self._bfs_order(states, closure))

        def move(subset, symbol):
            table = moves.get(symbol, {})
            reached = set()
            for state in subset:
                reached |= table.get(state, set())
            return close(reached)

        initial = close(self._final_states())
        states, transitions = subset_construction(
            self.input_symbols, initial, move
        )
        return ExtendedDFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states={
                subset for subset in states if self.initial_state in subset
            },
        )

    def brzozowski_minimize(self):
        """Return the minimal complete DFA, by reversing twice.

        Reversing and determinising (accessible subsets only) twice gives
        the minimal DFA of the language, whatever the automaton (DFA or
        NFA, with or without epsilon-transitions). The names of the states
        are nested frozensets.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedDFA
            A new complete DFA; ``self`` is not modified.

        Complexity
        ----------
        O(2^|Q|) in the worst case.

        References
        ----------
        Brzozowski, J. A. (1962). Canonical regular expressions and
        minimal state graphs for definite events.
        """
        return self._reverse_determinize()._reverse_determinize()
