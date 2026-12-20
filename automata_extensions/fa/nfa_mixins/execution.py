"""Module execution: defines ExecutionNFAMixin."""

from typing import FrozenSet, Iterable, List, Tuple

from typing import Any


class ExecutionNFAMixin:
    """Execution trace of an NFA on a word (item 16, NFA part).

    Depends on ``EpsilonMixin``.
    """

    __slots__ = ()

    def execution_trace(
        self, word: Iterable[str]
    ) -> List[Tuple[FrozenSet[Any], str, FrozenSet[Any]]]:
        """Return the sets of active states met while reading ``word``.

        The run starts from the epsilon-closure of the initial state. After
        each symbol the active set is the epsilon-closure of the states
        reached. Once the set is empty it stays empty (the run is dead).

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        list
            Triples (active states, symbol, next active states), one per
            symbol read.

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
        current = self.epsilon_closure(self.initial_state)
        trace = []
        for symbol in word:
            if symbol not in self.input_symbols:
                raise ValueError(
                    "symbol not in the alphabet: %r" % (symbol,)
                )
            following = self._move_closure(current, symbol)
            trace.append((current, symbol, following))
            current = following
        return trace
