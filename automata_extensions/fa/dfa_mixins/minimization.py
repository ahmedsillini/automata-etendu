"""Module minimization: defines MinimizationMixin."""

from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from ...utils.ordering import sorted_states, state_key


class MinimizationMixin:
    """Distinguishable states, Myhill-Nerode classes, minimisation.

    Items 29 to 32. A partial automaton is completed first (a missing
    transition stands for an implicit sink), so a sink state may appear
    in the tables and in the result of ``minimize``.
    """

    __slots__ = ()

    def _pair_rounds(self) -> Tuple[Any, Dict[FrozenSet[Any], Optional[int]]]:
        """Table-filling algorithm on the completed automaton.

        Returns the completed automaton and a dict mapping every pair of
        its states to the round at which the pair was marked (None if the
        two states are equivalent). Round 0 marks the pairs with exactly
        one final state; round k marks the unmarked pairs having a symbol
        that leads to a pair marked before round k.
        """
        automaton = self.complete()
        states = sorted_states(automaton.states)
        finals = frozenset(automaton.final_states)
        symbols = sorted_states(automaton.input_symbols)
        pairs = [
            frozenset({first, second})
            for index, first in enumerate(states)
            for second in states[index + 1:]
        ]
        rounds: Dict[FrozenSet[Any], Optional[int]] = {}
        for pair in pairs:
            first, second = tuple(pair)
            differ = (first in finals) != (second in finals)
            rounds[pair] = 0 if differ else None
        current = 0
        while True:
            current += 1
            marked_now = []
            for pair in pairs:
                if rounds[pair] is not None:
                    continue
                first, second = sorted_states(pair)
                for symbol in symbols:
                    image = frozenset({
                        automaton.transitions[first][symbol],
                        automaton.transitions[second][symbol],
                    })
                    if len(image) == 2 and rounds[image] is not None:
                        marked_now.append(pair)
                        break
            if not marked_now:
                break
            for pair in marked_now:
                rounds[pair] = current
        return automaton, rounds

    def distinguishable_states(self) -> FrozenSet[FrozenSet[Any]]:
        """Return the pairs of distinguishable states.

        Two states are distinguishable if some word leads one to a final
        state and the other to a non-final state.

        Parameters
        ----------
        None

        Returns
        -------
        frozenset
            Pairs (as frozensets of two states) marked by the table-filling
            algorithm.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (table-filling algorithm).
        """
        _automaton, rounds = self._pair_rounds()
        return frozenset(
            pair for pair, number in rounds.items() if number is not None
        )

    def pair_table(self) -> Dict[FrozenSet[Any], Optional[int]]:
        """Return the full table of pairs with their marking round.

        Parameters
        ----------
        None

        Returns
        -------
        dict
            Every pair of states mapped to the round (0, 1, ...) at which
            it was marked, or None if the two states are equivalent.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (table-filling algorithm).
        """
        _automaton, rounds = self._pair_rounds()
        return rounds

    def pair_table_str(self, show_round: bool = False) -> str:
        """Return the triangular table of pairs as text.

        Rows are labelled by the states except the first, columns by the
        states except the last. A cell holds the marking round (or "X" if
        ``show_round`` is False) and "-" for an unmarked pair.

        Parameters
        ----------
        show_round : bool, optional
            Show the round number instead of "X". Default False.

        Returns
        -------
        str
            The table, lines separated by newlines (empty string for an
            automaton with a single state).

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (table-filling algorithm).
        """
        automaton, rounds = self._pair_rounds()
        states = sorted_states(automaton.states)
        if len(states) < 2:
            return ""

        def cell(row, column):
            value = rounds[frozenset({row, column})]
            if value is None:
                return "-"
            return str(value) if show_round else "X"

        rows = states[1:]
        columns = states[:-1]
        cells = {
            row: [cell(row, column) for column in columns[:index + 1]]
            for index, row in enumerate(rows)
        }
        label_width = max(len(str(state)) for state in states)
        cell_width = max(
            [len(str(column)) for column in columns]
            + [len(text) for line in cells.values() for text in line]
        )
        lines = [
            " " * label_width
            + " ".join(str(column).rjust(cell_width) for column in columns)
        ]
        for row in rows:
            lines.append(
                str(row).rjust(label_width)
                + " "
                + " ".join(text.rjust(cell_width) for text in cells[row])
            )
        return "\n".join(lines)

    def print_pair_table(self, show_round: bool = False) -> None:
        """Print the text returned by ``pair_table_str``.

        Parameters
        ----------
        show_round : bool, optional
            Show the round number instead of "X". Default False.

        Returns
        -------
        None

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        print(self.pair_table_str(show_round=show_round))

    def equivalence_classes(self) -> List[FrozenSet[Any]]:
        """Return the classes of the Myhill-Nerode state equivalence.

        Two states are equivalent iff no word distinguishes them.

        Parameters
        ----------
        None

        Returns
        -------
        list
            The classes (frozensets) ordered by their smallest state; they
            partition the states of the completed automaton.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        automaton, rounds = self._pair_rounds()
        states = sorted_states(automaton.states)
        classes: List[FrozenSet[Any]] = []
        placed = set()
        for state in states:
            if state in placed:
                continue
            members = {state} | {
                other
                for other in states
                if other != state and rounds[frozenset({state, other})] is None
            }
            placed |= members
            classes.append(frozenset(members))
        return classes

    def is_minimal(self) -> bool:
        """Tell whether the automaton cannot be reduced.

        True iff every state is accessible and every equivalence class is
        a single state. A missing transition stands for an implicit sink,
        so a partial DFA without dead state can be minimal.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the automaton is minimal.

        Complexity
        ----------
        O(|Q|^4 * |Sigma|) in the worst case.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        if self.accessible_states() != frozenset(self.states):
            return False
        return all(len(group) == 1 for group in self.equivalence_classes())

    def _merge_classes(self, classes, keep_original_names: bool):
        """Quotient of a complete DFA by a partition of its states."""
        class_of = {state: group for group in classes for state in group}
        finals = frozenset(self.final_states)

        def name(group):
            if keep_original_names:
                return min(group, key=state_key)
            return group

        transitions = {}
        for group in classes:
            representative = min(group, key=state_key)
            transitions[name(group)] = {
                symbol: name(
                    class_of[self.transitions[representative][symbol]]
                )
                for symbol in self.input_symbols
            }
        return type(self)(
            states={name(group) for group in classes},
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=name(class_of[self.initial_state]),
            final_states={
                name(group)
                for group in classes
                if min(group, key=state_key) in finals
            },
            allow_partial=False,
        )

    def minimize(self, keep_original_names: bool = False):
        """Return the minimal complete DFA of the same language.

        The automaton is completed, its unreachable states are removed,
        then equivalent states are merged.

        Parameters
        ----------
        keep_original_names : bool, optional
            Name each state by its smallest original state instead of by
            the frozenset of the merged states. Default False.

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
        Languages, and Computation.
        """
        completed = self.complete()
        reachable = completed.induced_subautomaton(
            completed.accessible_states()
        )
        return reachable._merge_classes(
            reachable.equivalence_classes(), keep_original_names
        )
