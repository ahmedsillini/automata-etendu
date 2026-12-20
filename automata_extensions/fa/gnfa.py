"""ExtendedGNFA: ExtendedFA applied to the GNFA of automata-lib."""

from automata.fa.gnfa import GNFA

from .base import ExtendedFA

_ONLY_DFA_NFA = "%s works on DFAs and NFAs, not on a GNFA"


class ExtendedGNFA(ExtendedFA, GNFA):
    """GNFA with the generic extension algorithms."""

    __slots__ = ()

    def to_regex(self) -> str:
        """Return the regular expression of the GNFA (library version).

        The labels of a GNFA are already regular expressions, which the
        string-based elimination of ``RegexMixin`` cannot combine safely,
        so ``GNFA.to_regex`` of automata-lib is kept.

        Parameters
        ----------
        None

        Returns
        -------
        str
            The expression computed by automata-lib.

        Complexity
        ----------
        That of ``GNFA.to_regex`` (state elimination).

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return GNFA.to_regex(self)

    def to_regex_arden(self, order=None) -> str:
        """Not available: Arden's method works on DFAs and NFAs.

        Parameters
        ----------
        order : Iterable, optional
            Ignored.

        Returns
        -------
        str
            Never returns.

        Raises
        ------
        NotImplementedError
            Always.

        Complexity
        ----------
        O(1)

        References
        ----------
        None.
        """
        raise NotImplementedError(_ONLY_DFA_NFA % "to_regex_arden")

    def equation_system(self, order=None):
        """Not available: the system is built from DFAs and NFAs.

        Parameters
        ----------
        order : Iterable, optional
            Ignored.

        Returns
        -------
        EquationSystem
            Never returns.

        Raises
        ------
        NotImplementedError
            Always.

        Complexity
        ----------
        O(1)

        References
        ----------
        None.
        """
        raise NotImplementedError(_ONLY_DFA_NFA % "equation_system")

    def to_regex_optimum(self, max_orders: int = 120) -> str:
        """Not available: it works on DFAs and NFAs.

        Parameters
        ----------
        max_orders : int, optional
            Ignored.

        Returns
        -------
        str
            Never returns.

        Raises
        ------
        NotImplementedError
            Always.

        Complexity
        ----------
        O(1)

        References
        ----------
        None.
        """
        raise NotImplementedError(_ONLY_DFA_NFA % "to_regex_optimum")

    def to_regex_arden_optimum(self, max_orders: int = 120) -> str:
        """Not available: it works on DFAs and NFAs.

        Parameters
        ----------
        max_orders : int, optional
            Ignored.

        Returns
        -------
        str
            Never returns.

        Raises
        ------
        NotImplementedError
            Always.

        Complexity
        ----------
        O(1)

        References
        ----------
        None.
        """
        raise NotImplementedError(_ONLY_DFA_NFA % "to_regex_arden_optimum")

    def _final_states(self) -> frozenset:
        """A GNFA has a single final state, stored in ``final_state``."""
        return frozenset({self.final_state})

    def _structural_states(self) -> frozenset:
        """A well-formed GNFA keeps its initial and its final state."""
        return frozenset({self.initial_state, self.final_state})

    def _induced_parameters(self, keep) -> dict:
        """Restrict the labelled transitions to ``keep``."""
        transitions = {
            source: {
                target: label
                for target, label in row.items()
                if target in keep
            }
            for source, row in self.transitions.items()
            if source in keep
        }
        return {"states": keep, "transitions": transitions}
