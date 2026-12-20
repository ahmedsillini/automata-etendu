"""Module quotient_dfa: defines QuotientDFAMixin."""

from typing import Iterable


class QuotientDFAMixin:
    """Left quotient of a DFA by a word (item 47, DFA part).

    Depends on ``ExecutionMixin``. The suffix ``_word`` avoids
    ``NFA.left_quotient`` of automata-lib, which takes an automaton.
    """

    __slots__ = ()

    def left_quotient_word(self, word: Iterable[str]):
        """Return a DFA for {u : word.u is in the language}.

        The word is read from the initial state; the state reached becomes
        the initial state and the other components are unchanged (the
        result may have unreachable states). If the run of a partial DFA
        stops before the end of the word, the quotient is empty and a
        one-state automaton without final state is returned.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        ExtendedDFA
            A new DFA; ``self`` is not modified.

        Raises
        ------
        ValueError
            If a symbol of the word is not in the alphabet.

        Complexity
        ----------
        O(|word| + |Q| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        symbols = list(word)
        trace = self.execution_trace(symbols)
        if len(trace) < len(symbols):
            return type(self)(
                states={self.initial_state},
                input_symbols=self.input_symbols,
                transitions={self.initial_state: {}},
                initial_state=self.initial_state,
                final_states=set(),
                allow_partial=True,
            )
        reached = trace[-1][2] if trace else self.initial_state
        parameters = dict(self.input_parameters)
        parameters["initial_state"] = reached
        return type(self)(**parameters)
