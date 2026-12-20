"""Module determinization: defines DeterminizationMixin."""

from ...utils.construction import subset_construction


class DeterminizationMixin:
    """Subset construction (item 35).

    Depends on ``EpsilonMixin``.
    """

    __slots__ = ()

    def determinize(self):
        """Return a complete DFA of the same language (subset construction).

        The states of the DFA are frozensets of states of the NFA, created
        lazily from the epsilon-closure of the initial state. The empty
        set is a state when some subset has no move, so the result is
        complete. A subset is final if it contains a final state.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedDFA
            A new DFA; ``self`` is not modified.

        Complexity
        ----------
        O(2^|Q| * |Sigma| * (|Q| + |E|)) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (subset construction).
        """
        from ..dfa import ExtendedDFA

        initial = self.epsilon_closure(self.initial_state)
        states, transitions = subset_construction(
            self.input_symbols, initial, self._move_closure
        )
        finals = frozenset(self.final_states)
        return ExtendedDFA(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states={subset for subset in states if subset & finals},
        )

    def to_dfa(self):
        """Return a DFA of the same language (alias of ``determinize``).

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedDFA
            A new complete DFA.

        Complexity
        ----------
        O(2^|Q| * |Sigma| * (|Q| + |E|)) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.determinize()
