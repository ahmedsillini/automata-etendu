"""Module reverse: defines ReverseMixin."""

from ...utils.construction import fresh_name, nfa_from_rows


class ReverseMixin:
    """Reverse of an automaton (item 36).

    Meant for DFAs and NFAs. The name follows the ``NFA.reverse`` of
    automata-lib, which it replaces on ``ExtendedNFA``.
    """

    __slots__ = ()

    def reverse(self):
        """Return an NFA accepting the mirror of the language.

        Every transition is inverted. The initial state becomes the only
        final state. The final states become targets of epsilon-transitions
        from a new initial state, which is named "init" (a quote is added
        until the name is fresh).

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedNFA
            A new NFA; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        initial = fresh_name(self.states, "init")
        rows = {state: {} for state in self.states}
        rows[initial] = {}
        for source, target, symbol in self._labelled_edges():
            rows[target].setdefault(symbol, set()).add(source)
        finals = self._final_states()
        if finals:
            rows[initial][""] = set(finals)
        return nfa_from_rows(
            rows, self.input_symbols, initial, {self.initial_state}
        )
