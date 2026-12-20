"""Deterministic ordering of automaton states (any hashable label)."""

from typing import Any, Iterable, List


def state_key(state: Any):
    """Return a sort key that orders heterogeneous state labels.

    Numbers come first, then strings, tuples and frozensets (compared
    recursively), then any other object by type name and representation.
    The key never depends on the hash randomisation of Python.

    Parameters
    ----------
    state : Any
        A state label.

    Returns
    -------
    tuple
        A key comparable with the key of any other state.

    Complexity
    ----------
    O(size of the label); O(k log k) for a frozenset of k elements.

    References
    ----------
    None (implementation convenience).
    """
    if isinstance(state, (int, float)):
        return (0, state)
    if isinstance(state, str):
        return (1, state)
    if isinstance(state, tuple):
        return (2, tuple(state_key(item) for item in state))
    if isinstance(state, frozenset):
        return (3, tuple(sorted(state_key(item) for item in state)))
    return (4, type(state).__name__, repr(state))


def sorted_states(states: Iterable[Any]) -> List[Any]:
    """Return the given states as a list in a deterministic order.

    Parameters
    ----------
    states : Iterable[Any]
        State labels.

    Returns
    -------
    list
        The states sorted with ``state_key``.

    Complexity
    ----------
    O(k log k) comparisons for k states.

    References
    ----------
    None (implementation convenience).
    """
    return sorted(states, key=state_key)
