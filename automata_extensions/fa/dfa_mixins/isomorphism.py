"""Module isomorphism: defines IsomorphismMixin."""

from collections import deque

from ...utils.ordering import sorted_states


class IsomorphismMixin:
    """Isomorphism of two DFAs (item 26)."""

    __slots__ = ()

    def is_isomorphic_to(self, other) -> bool:
        """Tell whether the two DFAs are equal up to renaming of states.

        A simultaneous breadth-first traversal from the initial states
        builds a bijection and checks that it preserves the initial state,
        the final states and every transition. Only the accessible parts
        are compared: two automata that differ only by unreachable states
        are reported isomorphic. Different alphabets give False.

        Parameters
        ----------
        other : DFA
            A DFA (a plain automata-lib DFA is accepted).

        Returns
        -------
        bool
            True if a bijection between the accessible states exists.

        Complexity
        ----------
        O(|Q| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        other = self._coerce_dfa(other)
        if frozenset(self.input_symbols) != frozenset(other.input_symbols):
            return False
        finals_self = frozenset(self.final_states)
        finals_other = frozenset(other.final_states)
        symbols = sorted_states(self.input_symbols)
        mapping = {self.initial_state: other.initial_state}
        inverse = {other.initial_state: self.initial_state}
        queue = deque([self.initial_state])
        while queue:
            state = queue.popleft()
            image = mapping[state]
            if (state in finals_self) != (image in finals_other):
                return False
            row = self.transitions.get(state, {})
            image_row = other.transitions.get(image, {})
            if set(row) != set(image_row):
                return False
            for symbol in symbols:
                if symbol not in row:
                    continue
                target, image_target = row[symbol], image_row[symbol]
                if target in mapping:
                    if mapping[target] != image_target:
                        return False
                elif image_target in inverse:
                    return False
                else:
                    mapping[target] = image_target
                    inverse[image_target] = target
                    queue.append(target)
        return True
