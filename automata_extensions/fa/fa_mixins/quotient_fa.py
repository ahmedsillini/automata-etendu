"""Module quotient_fa: defines QuotientFAMixin."""

from typing import Iterable


class QuotientFAMixin:
    """Right quotient by a word, for every DFA or NFA (item 48).

    Depends on ``ReverseMixin`` and on the left quotient of the DFA and
    NFA mixins. The suffix ``_word`` avoids ``NFA.right_quotient`` of
    automata-lib, which takes an automaton.
    """

    __slots__ = ()

    def right_quotient_word(self, word: Iterable[str]):
        """Return an NFA for {u : u.word is in the language}.

        Dual construction: the right quotient by w is the mirror of the
        left quotient of the mirror automaton by the mirror word.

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
        O(|Q| + |E| + |word| * |Q| * (|Q| + |E|))

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        symbols = list(word)
        mirrored = self.reverse().left_quotient_word(symbols[::-1])
        return mirrored.reverse()
