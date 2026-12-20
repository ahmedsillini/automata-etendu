"""Module grammar_fa: defines GrammarFAMixin."""

from typing import Any, Dict, Iterable

from ...grammar.grammar import DerivationStep, Grammar
from ...utils.construction import fresh_name
from ...utils.ordering import sorted_states, state_key
from .visualisation import _state_label


class GrammarFAMixin:
    """Automaton to regular grammar and derivations (items 55, 56).

    Meant for DFAs and NFAs. Depends on ``GraphMixin``.
    """

    __slots__ = ()

    def _variable_names(self) -> Dict[Any, str]:
        """Give each state a variable name, distinct from the terminals."""
        taken = set(self.input_symbols)
        names = {}
        for state in sorted_states(self.states):
            base = _state_label(state).replace(" ", "") or "_"
            name = fresh_name(taken, base)
            taken.add(name)
            names[state] = name
        return names

    def to_grammar(self) -> Grammar:
        """Return the right-linear grammar of the automaton.

        The states are the variables (written as in the drawings, without
        spaces; a quote is added when a name is also a terminal) and the
        initial state is the start variable. A transition p -a-> q gives
        the production p -> a q, an epsilon-transition gives the unit
        production p -> q, and a final state p gives p -> epsilon.
        Alternatives are ordered by symbol, then by target, and the
        epsilon alternative comes last.

        Parameters
        ----------
        None

        Returns
        -------
        Grammar
            A new grammar; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| + |E| log |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (regular grammars and automata).
        """
        names = self._variable_names()
        rules = {name: [] for name in names.values()}
        edges = sorted(
            self._labelled_edges(),
            key=lambda edge: (
                state_key(edge[0]),
                str(edge[2]),
                state_key(edge[1]),
            ),
        )
        for source, target, symbol in edges:
            if symbol == "":
                rhs = (names[target],)
            else:
                rhs = (symbol, names[target])
            rules[names[source]].append(rhs)
        for final in sorted_states(self._final_states()):
            rules[names[final]].append(())
        return Grammar(
            rules, names[self.initial_state], terminals=self.input_symbols
        )

    def derivation_tree(self, word: Iterable[str]) -> DerivationStep:
        """Return a shortest derivation of ``word`` in the grammar.

        The grammar is the one of ``to_grammar``; for a right-linear
        grammar the derivation tree is a chain of steps. For a DFA the
        derivation is unique.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        DerivationStep
            The last step; use ``sequence()`` and ``word()``.

        Raises
        ------
        ValueError
            If the automaton does not accept the word.

        Complexity
        ----------
        O(|E| * (|word| + 1))

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (derivations).
        """
        return self.to_grammar().derive(word)
