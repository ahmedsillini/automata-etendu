"""Runtime patches for the third-party dependencies of automata-lib."""

import functools
import warnings

_PATCH_FLAG = "_automata_extensions_patched"


def _cached_method_descriptor_types():
    """Return the descriptor classes coming from the cached_method package.

    The classes are discovered on the methods of automata-lib that are
    decorated with ``cached_method``, so no private import is needed.
    """
    from automata.base.automaton import Automaton
    from automata.fa.dfa import DFA
    from automata.fa.fa import FA
    from automata.fa.gnfa import GNFA
    from automata.fa.nfa import NFA

    found = []
    for cls in (Automaton, FA, DFA, NFA, GNFA):
        for value in vars(cls).values():
            kind = type(value)
            if kind.__module__.split(".")[0] != "cached_method":
                continue
            if kind not in found:
                found.append(kind)
    return found


def _make_patched_get(original_get):
    @functools.wraps(original_get)
    def patched_get(self, instance, owner=None):
        bound = original_get(self, instance, owner)
        if instance is None or not callable(bound):
            return bound

        @functools.wraps(bound)
        def call_with_strong_reference(*args, **kwargs):
            return bound(*args, **kwargs)

        # A strong reference that lives as long as the callable does.
        call_with_strong_reference.instance = instance
        return call_with_strong_reference

    setattr(patched_get, _PATCH_FLAG, True)
    return patched_get


def patch_cached_method():
    """Keep a strong reference to the instance during a cached call.

    Fixes ``RuntimeError: Bound object has been garbage collected`` raised
    by chained calls on temporary objects such as ``(d - d).isempty()``.
    The cache itself keeps its weak reference.

    Parameters
    ----------
    None

    Returns
    -------
    bool
        True if a patch was applied by this call, False otherwise
        (already applied, or no cached_method descriptor found).

    Complexity
    ----------
    O(1)

    References
    ----------
    Project documentation v1, section 11.
    """
    kinds = _cached_method_descriptor_types()
    if not kinds:
        warnings.warn(
            "patch_cached_method: no cached_method descriptor found in "
            "automata-lib, nothing was patched.",
            RuntimeWarning,
            stacklevel=2,
        )
        return False
    applied = False
    for kind in kinds:
        original_get = kind.__get__
        if getattr(original_get, _PATCH_FLAG, False):
            continue
        kind.__get__ = _make_patched_get(original_get)
        applied = True
    return applied


def is_cached_method_patched():
    """Return True if every cached_method descriptor class is patched.

    Parameters
    ----------
    None

    Returns
    -------
    bool
        True if at least one descriptor class was found and all of them
        carry the patch.

    Complexity
    ----------
    O(number of classes of automata-lib)

    References
    ----------
    Project documentation v1, section 11.
    """
    kinds = _cached_method_descriptor_types()
    return bool(kinds) and all(
        getattr(kind.__get__, _PATCH_FLAG, False) for kind in kinds
    )
