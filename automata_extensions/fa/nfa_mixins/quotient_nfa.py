"""Module quotient_nfa: defines QuotientNFAMixin."""

from typing import Iterable

from ...utils.construction import fresh_name, nfa_from_rows


class QuotientNFAMixin:
    """Left quotient of an NFA by a word (item 47, NFA part).

    Depends on ``ExecutionNFAMixin`` and ``EpsilonMixin``. The suffix
    ``_word`` avoids ``NFA.left_quotient`` of automata-lib, which takes an
    automaton.
    """

    __slots__ = ()

    def left_quotient_word(self, word: Iterable[str]):
        """Return an NFA for {u : word.u is in the language}.

        The set of states reached after reading the word (epsilon-closed)
        is reached from a new initial state by epsilon-transitions. The
        name of the new state is "init" (quotes are added until it is
        fresh). If no state is reached the quotient is empty.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        ExtendedNFA
            A new NFA; ``self`` is not modified.

        Raises
        ------
        ValueError
            If a symbol of the word is not in the alphabet.

        Complexity
        ----------
        O(|word| * |Q| * (|Q| + |E|))

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        trace = self.execution_trace(list(word))
        if trace:
            reached = trace[-1][2]
        else:
            reached = self.epsilon_closure(self.initial_state)
        initial = fresh_name(self.states, "init")
        rows = {
            state: {
                symbol: set(targets)
                for symbol, targets in self.transitions.get(state, {}).items()
            }
            for state in self.states
        }
        rows[initial] = {"": set(reached)}
        return nfa_from_rows(
            rows, self.input_symbols, initial, self.final_states
        )
