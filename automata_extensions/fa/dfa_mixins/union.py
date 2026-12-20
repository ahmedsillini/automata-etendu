"""Module union: defines UnionMixin."""


class UnionMixin:
    """Union of two DFAs by the product construction (item 42).

    It replaces ``DFA.union`` of automata-lib on ``ExtendedDFA`` and takes
    priority over the NFA version of ``LanguageOperationsMixin``.
    """

    __slots__ = ()

    def union(
        self, other, *, retain_names: bool = False, minify: bool = False
    ):
        """Return a complete DFA for L(self) united with L(other).

        Both operands are completed first (a missing transition would
        otherwise lose words), then a pair is final when one of its two
        states is final.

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
        TypeError
            If ``other`` is not a DFA (use ``other.union(self)`` to unite
            an NFA with a DFA).

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|) without minification.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (product construction).
        """
        other = self._coerce_dfa(other)
        self._check_same_alphabet(other)
        first, second = self.complete(), other.complete()
        finals_first = frozenset(first.final_states)
        finals_second = frozenset(second.final_states)
        result = first.product(
            second,
            is_final=lambda one, two: (
                one in finals_first or two in finals_second
            ),
        )
        return self._finish_binary(result, retain_names, minify)
