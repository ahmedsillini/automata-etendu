"""Module product: defines ProductMixin."""

from collections import deque
from typing import Any, Callable, Optional

from automata.fa.dfa import DFA

from ...utils.ordering import sorted_states


class ProductMixin:
    """Synchronised product and intersection of DFAs (items 23, 43).

    The helpers ``_coerce_dfa``, ``_check_same_alphabet`` and
    ``_finish_binary`` are shared with the mixins that combine two
    automata. The signature of ``intersection`` follows
    ``DFA.intersection`` of automata-lib (keyword-only options), which it
    replaces; only the default of ``minify`` differs (False here).
    """

    __slots__ = ()

    def _coerce_dfa(self, other):
        """Return ``other`` as an instance of the class of ``self``."""
        if isinstance(other, type(self)):
            return other
        if not isinstance(other, DFA):
            raise TypeError("expected a DFA, got %s" % type(other).__name__)
        return type(self)(
            states=other.states,
            input_symbols=other.input_symbols,
            transitions=other.transitions,
            initial_state=other.initial_state,
            final_states=other.final_states,
            allow_partial=getattr(other, "allow_partial", False),
        )

    def _check_same_alphabet(self, other) -> None:
        """Raise ValueError if the two alphabets differ."""
        if frozenset(self.input_symbols) != frozenset(other.input_symbols):
            raise ValueError("the two automata have different alphabets")

    def _finish_binary(self, result, retain_names: bool, minify: bool):
        """Complete a product result, then minimise it on request."""
        result = result.complete()
        if minify:
            return result.minimize(keep_original_names=retain_names)
        return result

    def product(
        self, other, is_final: Optional[Callable[[Any, Any], bool]] = None
    ):
        """Return the product DFA, built lazily from the initial pair.

        Only the pairs reachable from the pair of initial states are
        created. A pair has a transition on a symbol only if both
        components have one, so the result may be partial.

        Parameters
        ----------
        other : DFA
            A DFA on the same alphabet.
        is_final : callable, optional
            ``is_final(s1, s2)`` tells whether the pair (s1, s2) is final.
            By default a pair is final when both states are final (the
            intersection of the languages).

        Returns
        -------
        ExtendedDFA
            A new DFA whose states are pairs (state of self, state of
            other); ``self`` and ``other`` are not modified.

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
        Languages, and Computation (product construction).
        """
        other = self._coerce_dfa(other)
        self._check_same_alphabet(other)
        if is_final is None:
            finals_self = frozenset(self.final_states)
            finals_other = frozenset(other.final_states)

            def is_final(first, second):
                return first in finals_self and second in finals_other

        symbols = sorted_states(self.input_symbols)
        initial = (self.initial_state, other.initial_state)
        states = {initial}
        transitions = {}
        queue = deque([initial])
        while queue:
            pair = queue.popleft()
            first, second = pair
            row_self = self.transitions.get(first, {})
            row_other = other.transitions.get(second, {})
            row = {}
            for symbol in symbols:
                if symbol in row_self and symbol in row_other:
                    following = (row_self[symbol], row_other[symbol])
                    if following not in states:
                        states.add(following)
                        queue.append(following)
                    row[symbol] = following
            transitions[pair] = row
        finals = {pair for pair in states if is_final(pair[0], pair[1])}
        return type(self)(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=finals,
            allow_partial=True,
        )

    def intersection(
        self, other, *, retain_names: bool = False, minify: bool = False
    ):
        """Return a complete DFA for L(self) intersected with L(other).

        The product of the two automata with the pairs of final states as
        final states, completed if one operand is partial.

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
        Languages, and Computation (product construction).
        """
        return self._finish_binary(self.product(other), retain_names, minify)
