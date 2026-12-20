"""Module regex_arden: defines ArdenMixin."""

from typing import Any, Iterable, Optional

from ...regex.algebra import TextAlgebra
from ...regex.equations import CONSTANT, EquationSystem
from ...utils.ordering import sorted_states
from ...utils.regex_text import symbol_text, union


class ArdenMixin:
    """Automaton to regular expression by Arden's lemma (items 54, 58).

    Meant for DFAs and NFAs. Depends on ``RegexMixin`` (ordering helpers)
    and ``GrammarFAMixin`` (variable names).
    """

    __slots__ = ()

    def equation_system(
        self, order: Optional[Iterable[Any]] = None
    ) -> EquationSystem:
        """Return the system of rational equations of the automaton.

        Each state q gives the variable X_q and the equation
        X_q = sum of (symbol X_p) over the transitions q -> p, plus the
        empty word when q is final. An epsilon-transition has the empty
        word as coefficient; parallel transitions are united.

        Parameters
        ----------
        order : Iterable, optional
            The order of the variables; each state must appear exactly
            once. Default: the order of ``sorted_states``.

        Returns
        -------
        EquationSystem
            A new system; ``self`` is not modified.

        Raises
        ------
        ValueError
            If ``order`` is not a permutation of the states.

        Complexity
        ----------
        O(|Q| + |E| log |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        variables = self._elimination_order(order)
        equations = {state: {} for state in variables}

        def add(terms, key, label):
            terms[key] = union(terms.get(key), label)

        for source, target, symbol in self._sorted_edges():
            add(equations[source], target, symbol_text(symbol))
        for final in sorted_states(self._final_states()):
            add(equations[final], CONSTANT, "")
        return EquationSystem(
            variables, equations, names=self._variable_names()
        )

    def to_regex_arden(self, order: Optional[Iterable[Any]] = None) -> str:
        """Return a regular expression, by solving the system of equations.

        The system of ``equation_system`` is solved with Arden's lemma
        (see ``EquationSystem.solve``) and the result is the value of the
        variable of the initial state.

        Parameters
        ----------
        order : Iterable, optional
            The order of the variables; each state must appear exactly
            once. Default: the order of ``sorted_states``.

        Returns
        -------
        str
            The regular expression (the empty-set character for the empty
            language, "()" for the language of the empty word).

        Raises
        ------
        ValueError
            If ``order`` is not a permutation of the states.

        Complexity
        ----------
        O(|Q|^3) operations on expressions, whose size may grow
        exponentially.

        References
        ----------
        Arden, D. N. (1961). Delayed-logic and finite-state machines.
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        values = self.equation_system(order).solve()
        return TextAlgebra.render(values[self.initial_state])
