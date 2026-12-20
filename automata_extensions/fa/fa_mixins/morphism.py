"""Module morphism: defines MorphismMixin."""

from typing import Any, Mapping, Optional

from ...utils.construction import nfa_from_rows


class MorphismMixin:
    """Morphisms of automata: test, merging, projection (item 61).

    Meant for DFAs and NFAs. Depends on ``GraphMixin``.
    """

    __slots__ = ()

    def is_morphism_to(
        self, other, state_map: Mapping[Any, Any], strict: bool = False
    ) -> bool:
        """Tell whether ``state_map`` is a morphism from self to other.

        The map must give an image in ``other`` to every state of
        ``self``, send the initial state to the initial state, send every
        transition p -a-> q to a transition f(p) -a-> f(q) of ``other``
        (epsilon-transitions included) and every final state to a final
        state. With ``strict`` the final states must also be reflected: q
        is final iff f(q) is final, which makes the languages equal for
        DFAs.

        Parameters
        ----------
        other : DFA or NFA
            The target automaton (a plain automata-lib one is accepted).
        state_map : Mapping
            Each state of ``self`` mapped to a state of ``other``.
        strict : bool, optional
            Also require that non-final states are sent to non-final
            states. Default False.

        Returns
        -------
        bool
            True if the map is a morphism (False for a map that is not
            total or leaves the states of ``other``).

        Complexity
        ----------
        O(|E1| + |Q1|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        if set(state_map) != set(self.states):
            return False
        targets = frozenset(other.states)
        if any(image not in targets for image in state_map.values()):
            return False
        if state_map[self.initial_state] != other.initial_state:
            return False
        other_edges = set(other.iter_transitions())
        for source, target, symbol in self.iter_transitions():
            image = (state_map[source], state_map[target], symbol)
            if image not in other_edges:
                return False
        finals = self._final_states()
        other_finals = frozenset(other.final_states)
        if any(state_map[state] not in other_finals for state in finals):
            return False
        if strict:
            for state in self.states:
                if state not in finals and state_map[state] in other_finals:
                    return False
        return True

    def quotient_by(self, state_map: Mapping[Any, Any]):
        """Return the automaton obtained by merging states through a map.

        Every state is replaced by its image, so states with the same
        image are merged and the transitions follow. Unlike ``minimize``
        the merge need not be a congruence: the result may be
        nondeterministic and may accept more words, hence an NFA. The map
        is a morphism to the result (non strict).

        Parameters
        ----------
        state_map : Mapping
            Each state mapped to its image (a new name is allowed).

        Returns
        -------
        ExtendedNFA
            A new NFA whose states are the images; ``self`` is not
            modified.

        Raises
        ------
        ValueError
            If ``state_map`` does not give an image to every state.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        if set(state_map) != set(self.states):
            raise ValueError("state_map must give an image to every state")
        rows = {image: {} for image in state_map.values()}
        for source, target, symbol in self._labelled_edges():
            rows[state_map[source]].setdefault(symbol, set()).add(
                state_map[target]
            )
        finals = {state_map[state] for state in self._final_states()}
        return nfa_from_rows(
            rows,
            self.input_symbols,
            state_map[self.initial_state],
            finals,
        )

    def project(self, symbol_map: Mapping[str, Optional[str]]):
        """Return the automaton of the image of the language by a map.

        Each symbol is replaced by its image in ``symbol_map``; a symbol
        mapped to None (or to the empty string) is erased, which gives an
        epsilon-transition. The symbols that are not in the map are kept.
        The states do not change.

        Parameters
        ----------
        symbol_map : Mapping
            Symbols mapped to a new symbol, or to None to erase them.

        Returns
        -------
        ExtendedNFA
            A new NFA for the image of the language; ``self`` is not
            modified.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (homomorphisms).
        """

        def image(symbol: str) -> str:
            if symbol == "":
                return ""
            mapped = symbol_map.get(symbol, symbol)
            return "" if mapped is None else mapped

        rows = {state: {} for state in self.states}
        for source, target, symbol in self._labelled_edges():
            rows[source].setdefault(image(symbol), set()).add(target)
        alphabet = {image(symbol) for symbol in self.input_symbols} - {""}
        return nfa_from_rows(
            rows, alphabet, self.initial_state, self._final_states()
        )
