"""Module determinism: defines DeterminismMixin."""


class DeterminismMixin:
    """Determinism test, valid for every kind of finite automaton (item 33).

    Depends on ``GraphMixin`` (labelled edges).
    """

    __slots__ = ()

    def is_deterministic(self) -> bool:
        """Tell whether the transition function is deterministic.

        True iff there is no epsilon-transition and no state has two
        transitions on the same symbol. Missing transitions are allowed, so
        a partial DFA is deterministic. For a GNFA the labels are read as
        symbols (its empty label counts as epsilon).

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the automaton is deterministic.

        Complexity
        ----------
        O(|E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        seen = set()
        for source, _target, symbol in self._labelled_edges():
            if symbol == "":
                return False
            key = (source, symbol)
            if key in seen:
                return False
            seen.add(key)
        return True
