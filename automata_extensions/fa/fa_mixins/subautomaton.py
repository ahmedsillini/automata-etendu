"""Module subautomaton: defines SubautomatonMixin."""

from typing import Any, FrozenSet, Iterable


class SubautomatonMixin:
    """Sub-automaton induced by a subset of states.

    The shape of the transitions depends on the kind of automaton, so the
    classes ``ExtendedDFA``, ``ExtendedNFA`` and ``ExtendedGNFA`` provide
    the hook ``_induced_parameters``.
    """

    __slots__ = ()

    def _structural_states(self) -> FrozenSet[Any]:
        """States that a well-formed automaton of this kind cannot lose."""
        return frozenset({self.initial_state})

    def _induced_parameters(self, keep: FrozenSet[Any]) -> dict:
        """Constructor parameters that change when restricting to ``keep``."""
        raise NotImplementedError(
            "%s does not define _induced_parameters" % type(self).__name__
        )

    def induced_subautomaton(self, states: Iterable[Any]):
        """Return the sub-automaton induced by ``states``.

        Transitions leaving the subset are dropped, so a DFA becomes a
        partial DFA.

        Parameters
        ----------
        states : Iterable[Any]
            The states to keep. They must be states of the automaton and
            include the initial state (and the final state of a GNFA).

        Returns
        -------
        ExtendedFA
            A new automaton of the same class; ``self`` is not modified.

        Raises
        ------
        ValueError
            If a state is unknown or a required state is missing.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        keep = frozenset(states)
        unknown = keep - frozenset(self.states)
        if unknown:
            raise ValueError(
                "unknown states: %r" % (sorted(map(repr, unknown)),)
            )
        missing = self._structural_states() - keep
        if missing:
            raise ValueError(
                "required states missing: %r" % (sorted(map(repr, missing)),)
            )
        parameters = dict(self.input_parameters)
        parameters.update(self._induced_parameters(keep))
        return type(self)(**parameters)
