"""ExtendedFA: aggregation of the generic finite-automaton mixins."""

from typing import Any, Dict

from automata.fa.fa import FA

from .fa_mixins import (
    GraphMixin,
    AccessibilityMixin,
    RegexMixin,
    ArdenMixin,
    RegexOptimumMixin,
    ReverseMixin,
    BrzozowskiMixin,
    MorphismMixin,
    WordMixin,
    TraversalMixin,
    CycleMixin,
    SCCMixin,
    SubautomatonMixin,
    LanguageOperationsMixin,
    VisualisationMixin,
    DeterminismMixin,
    QuotientFAMixin,
    GrammarFAMixin,
)


class ExtendedFA(
    GraphMixin,
    AccessibilityMixin,
    RegexMixin,
    ArdenMixin,
    RegexOptimumMixin,
    ReverseMixin,
    BrzozowskiMixin,
    MorphismMixin,
    WordMixin,
    TraversalMixin,
    CycleMixin,
    SCCMixin,
    SubautomatonMixin,
    LanguageOperationsMixin,
    VisualisationMixin,
    DeterminismMixin,
    QuotientFAMixin,
    GrammarFAMixin,
    FA,
):
    """Finite automaton enriched with every generic mixin.

    The mixins come before ``FA`` so that their methods take priority in
    the MRO. No method of this class ever modifies ``self``.
    """

    __slots__ = ()

    @property
    def input_parameters(self) -> Dict[str, Any]:
        """Constructor arguments rebuilt from the slots of the whole MRO.

        Parameters
        ----------
        None

        Returns
        -------
        dict
            Public slot names mapped to their values. Slots whose name
            starts with an underscore (internal caches) are skipped.

        Complexity
        ----------
        O(|MRO| + |slots|)

        References
        ----------
        Design note: a class-level ``__slots__ = ()`` on the mixins hides
        the slots of DFA/NFA/GNFA from a lookup on ``type(self)``.
        """
        parameters: Dict[str, Any] = {}
        for klass in type(self).__mro__:
            slots = klass.__dict__.get("__slots__", ())
            if isinstance(slots, str):
                slots = (slots,)
            for slot in slots:
                if slot.startswith("_") or slot in parameters:
                    continue
                parameters[slot] = getattr(self, slot)
        return parameters

    def copy(self) -> "ExtendedFA":
        """Return a new automaton of the same class, with an empty cache.

        Parameters
        ----------
        None

        Returns
        -------
        ExtendedFA
            A distinct object rebuilt from ``input_parameters``. The
            components are immutable, so sharing them is safe.

        Complexity
        ----------
        O(|Q| * |Sigma|) (validation done by the constructor)

        References
        ----------
        None.
        """
        return type(self)(**self.input_parameters)
