"""Module completeness: defines CompletenessMixin."""

from typing import Any

from ...utils.construction import fresh_name


class CompletenessMixin:
    """Completeness test and completion of a DFA (items 20, 21)."""

    __slots__ = ()

    def is_complete(self) -> bool:
        """Tell whether every state has a transition on every symbol.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the transition function is total.

        Complexity
        ----------
        O(|Q| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return all(
            symbol in self.transitions.get(state, {})
            for state in self.states
            for symbol in self.input_symbols
        )

    def complete(self, sink: Any = "sink"):
        """Return an equivalent complete DFA, adding a sink state if needed.

        Every missing transition goes to the sink, which loops on every
        symbol and is not final. A complete automaton is returned as a new
        equal object. If ``sink`` is already a state, a quote is appended
        to the name until it is fresh.

        Parameters
        ----------
        sink : Any, optional
            Name of the sink state. Default "sink".

        Returns
        -------
        ExtendedDFA
            A new complete DFA; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        if self.is_complete():
            return self.copy()
        name = fresh_name(self.states, sink)
        transitions = {}
        for state in self.states:
            row = dict(self.transitions.get(state, {}))
            for symbol in self.input_symbols:
                row.setdefault(symbol, name)
            transitions[state] = row
        transitions[name] = {symbol: name for symbol in self.input_symbols}
        parameters = dict(self.input_parameters)
        parameters.update(
            states=frozenset(self.states) | {name},
            transitions=transitions,
            allow_partial=False,
        )
        return type(self)(**parameters)
