"""Module elimination: defines EliminationMixin."""


class EliminationMixin:
    """Removal of the epsilon-transitions of an NFA (item 37).

    Depends on ``EpsilonMixin``.
    """

    __slots__ = ()

    def remove_epsilon_transitions(self):
        """Return an equivalent NFA without epsilon-transitions.

        The new transition of ``q`` on ``a`` goes to every state reached
        by ``a`` from a state of the epsilon-closure of ``q``. A state is
        final iff its closure contains a final state.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedNFA
            A new NFA with the same states; ``self`` is not modified.

        Complexity
        ----------
        O(|Q|^2 * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (elimination of epsilon-transitions).
        """
        closures = {
            state: self.epsilon_closure(state) for state in self.states
        }
        finals = frozenset(self.final_states)
        transitions = {}
        for state in self.states:
            row = {}
            for symbol in self.input_symbols:
                targets = set()
                for member in closures[state]:
                    targets |= self.transitions.get(member, {}).get(
                        symbol, frozenset()
                    )
                if targets:
                    row[symbol] = frozenset(targets)
            transitions[state] = row
        parameters = dict(self.input_parameters)
        parameters.update(
            transitions=transitions,
            final_states={
                state for state in self.states if closures[state] & finals
            },
        )
        return type(self)(**parameters)

    def eliminate_lambda(self):
        """Replace ``NFA.eliminate_lambda`` of automata-lib.

        It fails on the extended classes, so it delegates to
        ``remove_epsilon_transitions``.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedNFA
            A new NFA without epsilon-transitions.

        Complexity
        ----------
        O(|Q|^2 * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.remove_epsilon_transitions()
