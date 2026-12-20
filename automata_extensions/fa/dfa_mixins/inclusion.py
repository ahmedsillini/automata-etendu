"""Module inclusion: defines InclusionMixin."""


class InclusionMixin:
    """Inclusion and equality of languages (items 24, 25).

    Depends on ``ProductMixin``, ``ComplementMixin`` and ``CycleMixin``.
    """

    __slots__ = ()

    def is_included_in(self, other) -> bool:
        """Tell whether L(self) is included in L(other).

        L1 is included in L2 iff L1 intersected with the complement of L2
        is empty.

        Parameters
        ----------
        other : DFA
            A DFA on the same alphabet (a plain automata-lib DFA is
            accepted).

        Returns
        -------
        bool
            True if every word accepted by ``self`` is accepted by
            ``other``.

        Raises
        ------
        ValueError
            If the alphabets differ.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        other = self._coerce_dfa(other)
        self._check_same_alphabet(other)
        return self.product(other.complement()).is_empty()

    def is_equivalent(self, other) -> bool:
        """Tell whether the two automata accept the same language.

        Double inclusion.

        Parameters
        ----------
        other : DFA
            A DFA on the same alphabet.

        Returns
        -------
        bool
            True if L(self) = L(other).

        Raises
        ------
        ValueError
            If the alphabets differ.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        other = self._coerce_dfa(other)
        return self.is_included_in(other) and other.is_included_in(self)
