"""Module language_operations: defines LanguageOperationsMixin."""

from typing import Any, Callable, Dict, Set

from ...utils.construction import fresh_name, nfa_from_rows

Rows = Dict[Any, Dict[str, Set[Any]]]


def _rows(automaton, rename: Callable[[Any], Any]) -> Rows:
    """Transition rows of a DFA or NFA, with every state renamed."""
    rows: Rows = {rename(state): {} for state in automaton.states}
    for source, target, symbol in automaton.iter_transitions():
        rows[rename(source)].setdefault(symbol, set()).add(rename(target))
    return rows


class LanguageOperationsMixin:
    """Rational operations built with epsilon-transitions (items 42, 45, 46).

    The results are NFAs. The operands may be any DFA or NFA (also plain
    automata-lib objects) and may have different alphabets: the result
    uses the union of the alphabets. On ``ExtendedDFA`` the method
    ``union`` is replaced by the product version of ``UnionMixin``.
    """

    __slots__ = ()

    def union(self, other):
        """Return an NFA for L(self) united with L(other).

        A new initial state "init" has epsilon-transitions to the two
        initial states. The states of the operands are renamed
        (1, state) and (2, state) so that they cannot clash.

        Parameters
        ----------
        other : DFA or NFA
            The second automaton.

        Returns
        -------
        ExtendedNFA
            A new NFA; the operands are not modified.

        Complexity
        ----------
        O(|Q1| + |E1| + |Q2| + |E2|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        initial = "init"
        rows = {
            **_rows(self, lambda state: (1, state)),
            **_rows(other, lambda state: (2, state)),
            initial: {
                "": {(1, self.initial_state), (2, other.initial_state)}
            },
        }
        finals = {(1, state) for state in self.final_states} | {
            (2, state) for state in other.final_states
        }
        symbols = frozenset(self.input_symbols) | frozenset(
            other.input_symbols
        )
        return nfa_from_rows(rows, symbols, initial, finals)

    def concatenation(self, other):
        """Return an NFA for the concatenation L(self) . L(other).

        Every final state of ``self`` gets an epsilon-transition to the
        initial state of ``other``. The states of the operands are renamed
        (1, state) and (2, state).

        Parameters
        ----------
        other : DFA or NFA
            The second automaton.

        Returns
        -------
        ExtendedNFA
            A new NFA; the operands are not modified.

        Complexity
        ----------
        O(|Q1| + |E1| + |Q2| + |E2|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        rows = {
            **_rows(self, lambda state: (1, state)),
            **_rows(other, lambda state: (2, state)),
        }
        for final in self.final_states:
            rows[(1, final)].setdefault("", set()).add(
                (2, other.initial_state)
            )
        symbols = frozenset(self.input_symbols) | frozenset(
            other.input_symbols
        )
        return nfa_from_rows(
            rows,
            symbols,
            (1, self.initial_state),
            {(2, state) for state in other.final_states},
        )

    def kleene_star(self):
        """Return an NFA for the Kleene star of the language.

        A new initial state, which is also final, has an
        epsilon-transition to the old initial state; every old final state
        gets an epsilon-transition back to the new initial state. The name
        is "init" (quotes are added until it is fresh).

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedNFA
            A new NFA; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        initial = fresh_name(self.states, "init")
        rows = _rows(self, lambda state: state)
        rows[initial] = {"": {self.initial_state}}
        for final in self.final_states:
            rows[final].setdefault("", set()).add(initial)
        return nfa_from_rows(rows, self.input_symbols, initial, {initial})
