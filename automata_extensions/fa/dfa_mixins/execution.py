"""Module execution: defines ExecutionMixin."""

from typing import Any, Iterable, List, Tuple


class ExecutionMixin:
    """Execution trace of a DFA on a word (item 16, DFA part)."""

    __slots__ = ()

    def execution_trace(
        self, word: Iterable[str]
    ) -> List[Tuple[Any, str, Any]]:
        """Return the transitions followed while reading ``word``.

        The run starts in the initial state. When no transition exists
        (partial DFA) the run stops and the trace ends there; whether the
        word is accepted is answered by ``accepts``.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        list
            Triples (state, symbol, next state), one per symbol read.

        Raises
        ------
        ValueError
            If a symbol of the word is not in the alphabet.

        Complexity
        ----------
        O(|word|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        state = self.initial_state
        trace = []
        for symbol in word:
            if symbol not in self.input_symbols:
                raise ValueError(
                    "symbol not in the alphabet: %r" % (symbol,)
                )
            row = self.transitions.get(state, {})
            if symbol not in row:
                break
            target = row[symbol]
            trace.append((state, symbol, target))
            state = target
        return trace
