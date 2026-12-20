"""Arden's lemma and systems of rational equations (items 57 and 58)."""

from typing import Any, Dict, Iterable, Mapping, Optional

from ..utils.regex_text import EMPTY_SET, concat, star
from .algebra import TextAlgebra

EPSILON = "\u03b5"
Terms = Dict[Any, Optional[str]]


class _ConstantKey:
    """Type of CONSTANT, the key of the constant term of an equation."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "CONSTANT"


CONSTANT = _ConstantKey()


def arden(
    coefficient: Optional[str], constant: Optional[str]
) -> Optional[str]:
    """Return the least solution of X = coefficient X | constant.

    Arden's lemma: X = A* B. The labels are regular expression texts in
    the style of ``to_regex``: None is the empty set, the empty string is
    the empty word, and a union is written between parentheses (the text
    is concatenated without further parentheses). The star of a text of
    more than one character is parenthesised.

    Parameters
    ----------
    coefficient : str or None
        The expression A.
    constant : str or None
        The expression B.

    Returns
    -------
    str or None
        The expression A* B (None when the solution is the empty set).

    Complexity
    ----------
    O(|coefficient| + |constant|)

    References
    ----------
    Arden, D. N. (1961). Delayed-logic and finite-state machines.
    """
    return concat(star(coefficient), constant)


class EquationSystem:
    """A system X_i = sum_j A_ij X_j + c_i of rational equations.

    The coefficients are regular expression texts (see ``arden``); the
    empty string is the empty word and a missing term is the empty set.
    The key ``CONSTANT`` stands for the constant term of an equation.

    Attributes
    ----------
    order : tuple
        The variables, in the order in which they are solved.
    equations : dict
        Each variable mapped to its terms ({variable or CONSTANT: text},
        in order; treat it as read-only).
    names : dict
        The display name of each variable.
    """

    __slots__ = ("order", "equations", "names")

    def __init__(
        self,
        order: Iterable[Any],
        equations: Mapping[Any, Mapping[Any, Optional[str]]],
        names: Optional[Mapping[Any, str]] = None,
    ) -> None:
        """Build a system.

        Parameters
        ----------
        order : Iterable
            The variables, each one once.
        equations : Mapping
            Each variable mapped to its terms.
        names : Mapping, optional
            The display names (``str`` of the variable by default).

        Raises
        ------
        ValueError
            If ``order`` does not list the variables of ``equations``
            exactly once, or if a term uses an unknown variable.

        Complexity
        ----------
        O(size of the system)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        variables = tuple(order)
        if len(set(variables)) != len(variables) or set(variables) != set(
            equations
        ):
            raise ValueError("order must list each variable exactly once")
        allowed = set(variables)
        table = {}
        for variable in variables:
            terms = dict(equations[variable])
            for key in terms:
                if key is not CONSTANT and key not in allowed:
                    raise ValueError(
                        "unknown variable in an equation: %r" % (key,)
                    )
            table[variable] = terms
        shown = {variable: str(variable) for variable in variables}
        if names is not None:
            shown.update(names)
        object.__setattr__(self, "order", variables)
        object.__setattr__(self, "equations", table)
        object.__setattr__(self, "names", shown)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("an EquationSystem is immutable")

    def __str__(self) -> str:
        lines = []
        for variable in self.order:
            parts = []
            for key, label in self.equations[variable].items():
                if label is None:
                    continue
                if key is CONSTANT:
                    parts.append(label or EPSILON)
                else:
                    parts.append("%sX%s" % (label, self.names[key]))
            body = " | ".join(parts) if parts else EMPTY_SET
            lines.append("X%s = %s" % (self.names[variable], body))
        return "\n".join(lines)

    def solve(
        self, order: Optional[Iterable[Any]] = None, algebra: Any = TextAlgebra
    ) -> Dict[Any, Any]:
        """Solve the system with Arden's lemma.

        The variables are taken in order. In every equation the terms are
        kept in the order of the variables (the constant last). For each
        variable, X = A X + B becomes X = A* B, and the result is
        substituted in the equations of the following variables, so that
        each equation only keeps later variables (forward elimination).
        Back substitution then gives every variable. The factor A* is kept
        in front of the sum of the remaining terms, so the results stay
        close to the steps.

        Parameters
        ----------
        order : Iterable, optional
            The order in which the variables are solved; each variable
            must appear once. Default: the order of the system.
        algebra : object, optional
            How expressions are represented: ``TextAlgebra`` (texts, the
            default) or ``TreeAlgebra`` (simplified syntax trees), both in
            ``automata_extensions.regex.algebra``.

        Returns
        -------
        dict
            Each variable mapped to its value in the algebra (None for
            the empty set).

        Raises
        ------
        ValueError
            If ``order`` is not a permutation of the variables.

        Complexity
        ----------
        O(n^3) operations on expressions, whose size may grow
        exponentially.

        References
        ----------
        Arden, D. N. (1961). Delayed-logic and finite-state machines.
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        sequence = self.order if order is None else tuple(order)
        if len(set(sequence)) != len(sequence) or set(sequence) != set(
            self.order
        ):
            raise ValueError("order must list each variable exactly once")
        position = {
            variable: number for number, variable in enumerate(sequence)
        }
        last = len(sequence)

        def ordered(terms: Dict[Any, Any]) -> Dict[Any, Any]:
            return dict(
                sorted(
                    terms.items(),
                    key=lambda item: (
                        last if item[0] is CONSTANT else position[item[0]]
                    ),
                )
            )

        def add(terms: Dict[Any, Any], key: Any, label: Any) -> None:
            terms[key] = algebra.union(terms.get(key), label)

        equations = {
            variable: ordered(
                {
                    key: None if label is None else algebra.label(label)
                    for key, label in terms.items()
                }
            )
            for variable, terms in self.equations.items()
        }
        solved = {}
        for index, variable in enumerate(sequence):
            terms = equations[variable]
            loop = algebra.star(terms.pop(variable, None))
            solved[variable] = (loop, dict(terms))
            for later in sequence[index + 1:]:
                current = equations[later]
                if variable not in current:
                    continue
                rebuilt: Dict[Any, Any] = {}
                for key, label in current.items():
                    if key is not CONSTANT and key == variable:
                        for rest_key, rest_label in terms.items():
                            add(
                                rebuilt,
                                rest_key,
                                algebra.concat(
                                    algebra.concat(label, loop), rest_label
                                ),
                            )
                    else:
                        add(rebuilt, key, label)
                equations[later] = ordered(rebuilt)
        values: Dict[Any, Any] = {}
        for variable in reversed(sequence):
            loop, terms = solved[variable]
            total = None
            for key, label in terms.items():
                if key is CONSTANT:
                    text = label
                else:
                    text = algebra.concat(label, values[key])
                total = algebra.union(total, text)
            values[variable] = algebra.concat(loop, total)
        return values
