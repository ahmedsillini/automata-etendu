"""Module residual: defines ResidualMixin."""

from collections import deque
from typing import List

from ...algebra.nerode import NerodeClass
from ...utils.ordering import sorted_states, state_key


class ResidualMixin:
    """Myhill-Nerode classes and residual automaton of a DFA (items 59, 60).

    A partial automaton is completed first (a missing transition stands
    for an implicit sink), so a state "sink" may appear in the classes.
    Depends on ``CompletenessMixin`` and ``MinimizationMixin``.
    """

    __slots__ = ()

    def myhill_nerode_classes(self) -> List[NerodeClass]:
        """Return the classes of the Myhill-Nerode equivalence of words.

        Two words are equivalent when they have the same left quotient.
        The words are explored breadth first from the initial state, so
        that each state gets its shortest word (shorter first, then
        alphabetical); the accessible states are then grouped by
        equivalence. The classes are ordered by their shortest word.

        Parameters
        ----------
        None

        Returns
        -------
        list
            One ``NerodeClass`` per quotient of the language; their number
            is the number of states of the minimal DFA.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case (equivalence classes).

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (Myhill-Nerode theorem).
        """
        automaton = self.complete()
        symbols = sorted_states(automaton.input_symbols)
        words = {automaton.initial_state: ()}
        queue = deque([automaton.initial_state])
        while queue:
            state = queue.popleft()
            for symbol in symbols:
                target = automaton.transitions[state][symbol]
                if target not in words:
                    words[target] = words[state] + (symbol,)
                    queue.append(target)
        finals = frozenset(automaton.final_states)
        found = []
        for group in automaton.equivalence_classes():
            members = frozenset(group) & frozenset(words)
            if not members:
                continue
            shortest = min(
                (words[state] for state in members),
                key=lambda word: (len(word), word),
            )
            found.append((shortest, members, bool(members & finals)))
        found.sort(key=lambda item: (len(item[0]), item[0]))
        return [
            NerodeClass("".join(word), members, accepting)
            for word, members, accepting in found
        ]

    def _renamed(self, mapping):
        """The same automaton with every state renamed (injective map)."""
        transitions = {
            mapping[state]: {
                symbol: mapping[target] for symbol, target in row.items()
            }
            for state, row in self.transitions.items()
        }
        parameters = dict(self.input_parameters)
        parameters.update(
            states=frozenset(mapping[state] for state in self.states),
            transitions=transitions,
            initial_state=mapping[self.initial_state],
            final_states=frozenset(
                mapping[state] for state in self.final_states
            ),
        )
        return type(self)(**parameters)

    def residual_automaton(self):
        """Return the automaton whose states are the quotients of the language.

        The state "q<i>" stands for the left quotient of the language by
        the shortest word of the i-th class of ``myhill_nerode_classes``.
        The initial state is the language itself, a state is final iff
        its quotient contains the empty word, and reading a leads from
        u^-1 L to (ua)^-1 L. It is the minimal complete DFA.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedDFA
            A new complete DFA; ``self`` is not modified.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (Myhill-Nerode theorem).
        """
        classes = self.myhill_nerode_classes()
        reduced = self.minimize(keep_original_names=True)
        names = {
            min(item.states, key=state_key): "q%d" % number
            for number, item in enumerate(classes)
        }
        return reduced._renamed(names)
