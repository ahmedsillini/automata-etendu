"""Module difference: defines DifferenceMixin."""


class DifferenceMixin:
    """Difference of two DFAs (item 44).

    It replaces ``DFA.difference`` of automata-lib on ``ExtendedDFA``.
    """

    __slots__ = ()

    def difference(
        self, other, *, retain_names: bool = False, minify: bool = False
    ):
        """Return a complete DFA for L(self) without L(other).

        The intersection with the complement of ``other``.

        Parameters
        ----------
        other : DFA
            A DFA on the same alphabet (a plain automata-lib DFA is
            accepted).
        retain_names : bool, optional
            Only used with ``minify``: name each state of the minimal
            automaton by a representative pair. Default False.
        minify : bool, optional
            Minimise the result with ``minimize``. Default False.

        Returns
        -------
        ExtendedDFA
            A new complete DFA; the operands are not modified.

        Raises
        ------
        ValueError
            If the alphabets differ.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|) without minification.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        other = self._coerce_dfa(other)
        self._check_same_alphabet(other)
        return self.intersection(
            other.complement(), retain_names=retain_names, minify=minify
        )
