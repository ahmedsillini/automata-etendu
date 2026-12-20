"""Module word: defines WordMixin."""

from typing import Iterable


class WordMixin:
    """Word recognition under a pedagogical name (item 15).

    A thin wrapper around ``accepts_input`` of automata-lib.
    """

    __slots__ = ()

    def accepts(self, word: Iterable[str]) -> bool:
        """Tell whether the automaton accepts ``word``.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        bool
            True if the word is accepted.

        Complexity
        ----------
        O(|word|) for a DFA; O(|word| * |Q|^2) for an NFA.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.accepts_input(word)
