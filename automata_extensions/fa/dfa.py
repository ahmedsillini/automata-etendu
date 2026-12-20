"""ExtendedDFA: ExtendedFA plus the DFA-specific mixins."""

from automata.fa.dfa import DFA

from .base import ExtendedFA
from .dfa_mixins import (
    CompletenessMixin,
    ComplementMixin,
    MinimizationMixin,
    ProductMixin,
    DifferenceMixin,
    UnionMixin,
    InclusionMixin,
    IsomorphismMixin,
    SyntacticMonoidMixin,
    ResidualMixin,
    PrefixMixin,
    ExecutionMixin,
    AnimationMixin,
    QuotientDFAMixin,
)


class ExtendedDFA(
    CompletenessMixin,
    ComplementMixin,
    MinimizationMixin,
    ProductMixin,
    DifferenceMixin,
    UnionMixin,
    InclusionMixin,
    IsomorphismMixin,
    SyntacticMonoidMixin,
    ResidualMixin,
    PrefixMixin,
    ExecutionMixin,
    AnimationMixin,
    QuotientDFAMixin,
    ExtendedFA,
    DFA,
):
    """DFA with the extension algorithms (DFA mixins first in the MRO)."""

    __slots__ = ()

    def _induced_parameters(self, keep) -> dict:
        """Restrict the transitions to ``keep``; the result may be partial."""
        transitions = {
            source: {
                symbol: target
                for symbol, target in row.items()
                if target in keep
            }
            for source, row in self.transitions.items()
            if source in keep
        }
        return {
            "states": keep,
            "transitions": transitions,
            "final_states": frozenset(self.final_states) & keep,
            "allow_partial": True,
        }
