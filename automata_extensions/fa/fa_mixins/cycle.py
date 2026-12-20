"""Module cycle: defines CycleMixin."""

from typing import Any, Iterable

from ...utils.ordering import sorted_states

_WHITE, _GREY, _BLACK = 0, 1, 2


class CycleMixin:
    """Cycle detection, emptiness and finiteness of the language.

    Depends on ``GraphMixin``, ``AccessibilityMixin`` and ``SCCMixin``.
    Cycles are cycles of the transition graph: an epsilon-cycle of an NFA
    counts as a cycle.
    """

    __slots__ = ()

    def _contains_cycle(self, starts: Iterable[Any]) -> bool:
        """Depth-first search looking for a back edge from ``starts``."""
        successors = self._successor_map()
        colour = {}
        for start in sorted_states(starts):
            if colour.get(start, _WHITE) != _WHITE:
                continue
            colour[start] = _GREY
            work = [(start, iter(sorted_states(successors[start])))]
            while work:
                state, neighbours = work[-1]
                for following in neighbours:
                    shade = colour.get(following, _WHITE)
                    if shade == _GREY:
                        return True
                    if shade == _WHITE:
                        colour[following] = _GREY
                        work.append(
                            (following,
                             iter(sorted_states(successors[following])))
                        )
                        break
                else:
                    colour[state] = _BLACK
                    work.pop()
        return False

    def has_cycle(self) -> bool:
        """Tell whether the transition graph contains a cycle.

        A self-loop is a cycle.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if some state can reach itself by a non-empty path.

        Complexity
        ----------
        O(|Q| + |E|), plus the sorting of the neighbours.

        References
        ----------
        Cormen, Leiserson, Rivest, Stein. Introduction to Algorithms
        (a depth-first search finds a cycle iff it finds a back edge).
        """
        return self._contains_cycle(self.states)

    def has_cycle_from(self, state: Any) -> bool:
        """Tell whether a cycle is reachable from ``state``.

        Parameters
        ----------
        state : Any
            A state of the automaton.

        Returns
        -------
        bool
            True if the part of the graph reachable from ``state``
            contains a cycle.

        Complexity
        ----------
        O(|Q| + |E|), plus the sorting of the neighbours.

        References
        ----------
        Cormen, Leiserson, Rivest, Stein. Introduction to Algorithms
        (back edge in a depth-first search).
        """
        self._check_state(state)
        return self._contains_cycle([state])

    def is_empty(self) -> bool:
        """Tell whether the language is empty.

        The language is empty iff no accessible state is final.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the automaton accepts no word.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return not (self.accessible_states() & self._final_states())

    def is_finite(self) -> bool:
        """Tell whether the language is finite.

        The language is infinite iff a cycle lies among the useful states
        and uses at least one transition that reads a symbol (a cycle of
        epsilon-transitions alone produces no new word). For a GNFA the
        empty label is taken as epsilon.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the automaton accepts finitely many words.

        Complexity
        ----------
        O(|Q| + |E|), plus the sorting of the neighbours.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (pumping lemma).
        """
        useful = self.useful_states()
        component_of = {}
        for number, component in enumerate(
            self.strongly_connected_components()
        ):
            for state in component:
                component_of[state] = number
        for source, target, symbol in self._labelled_edges():
            if source not in useful or target not in useful:
                continue
            if component_of[source] == component_of[target] and symbol != "":
                return False
        return True
