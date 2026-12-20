"""ExtendedNFA: ExtendedFA plus the NFA-specific mixins."""

from automata.fa.nfa import NFA

from .base import ExtendedFA
from .nfa_mixins import (
    DeterminizationMixin,
    EpsilonMixin,
    EliminationMixin,
    ThompsonMixin,
    QuotientNFAMixin,
    GrammarNFAMixin,
    ExecutionNFAMixin,
)


class ExtendedNFA(
    DeterminizationMixin,
    EpsilonMixin,
    EliminationMixin,
    ThompsonMixin,
    QuotientNFAMixin,
    GrammarNFAMixin,
    ExecutionNFAMixin,
    ExtendedFA,
    NFA,
):
    """NFA with the extension algorithms (NFA mixins first in the MRO)."""

    __slots__ = ()

    def _induced_parameters(self, keep) -> dict:
        """Restrict the transitions (epsilon ones included) to ``keep``."""
        transitions = {}
        for source, row in self.transitions.items():
            if source not in keep:
                continue
            kept_row = {}
            for symbol, targets in row.items():
                kept = frozenset(targets) & keep
                if kept:
                    kept_row[symbol] = kept
            transitions[source] = kept_row
        return {
            "states": keep,
            "transitions": transitions,
            "final_states": frozenset(self.final_states) & keep,
        }
