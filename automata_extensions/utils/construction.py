"""Construction helpers shared by the mixins."""

from collections import deque
from typing import (
    Any,
    Callable,
    Container,
    Dict,
    FrozenSet,
    Iterable,
    Set,
    Tuple,
)

from .ordering import sorted_states

Subset = FrozenSet[Any]
Rows = Dict[Any, Dict[str, Set[Any]]]


def fresh_name(taken: Container[Any], base: Any) -> Any:
    """Return ``base``, with quotes appended until it is not in ``taken``.

    Parameters
    ----------
    taken : Container
        The names already in use.
    base : Any
        The wished name.

    Returns
    -------
    Any
        ``base`` itself or ``base`` followed by one or more quotes.

    Complexity
    ----------
    O(k) membership tests for k quotes.

    References
    ----------
    None (implementation convenience).
    """
    name = base
    while name in taken:
        name = "%s'" % (name,)
    return name


def nfa_from_rows(
    rows: Rows,
    input_symbols: Iterable[str],
    initial: Any,
    finals: Iterable[Any],
):
    """Build an ``ExtendedNFA`` from transition rows.

    Parameters
    ----------
    rows : dict
        State mapped to {symbol: set of target states}; the empty string
        is the epsilon symbol. Every state must be a key.
    input_symbols : Iterable[str]
        The alphabet.
    initial : Any
        The initial state.
    finals : Iterable[Any]
        The final states.

    Returns
    -------
    ExtendedNFA
        The automaton (empty target sets are dropped).

    Complexity
    ----------
    O(|Q| + |E|)

    References
    ----------
    None (implementation convenience).
    """
    from ..fa.nfa import ExtendedNFA

    transitions = {
        state: {
            symbol: frozenset(targets)
            for symbol, targets in row.items()
            if targets
        }
        for state, row in rows.items()
    }
    return ExtendedNFA(
        states=set(rows),
        input_symbols=frozenset(input_symbols),
        transitions=transitions,
        initial_state=initial,
        final_states=set(finals),
    )


def subset_construction(
    symbols: Iterable[str],
    initial: Subset,
    move: Callable[[Subset, str], Subset],
) -> Tuple[Set[Subset], Dict[Subset, Dict[str, Subset]]]:
    """Lazy subset construction.

    Only the subsets reachable from ``initial`` are created. The empty
    subset is a state when some move leads to it, so the result is
    complete.

    Parameters
    ----------
    symbols : Iterable[str]
        The alphabet (without epsilon).
    initial : frozenset
        The initial subset (already closed under epsilon-moves).
    move : callable
        ``move(subset, symbol)`` gives the next subset, already closed
        under epsilon-moves.

    Returns
    -------
    tuple
        The set of subsets and the transition table of the DFA.

    Complexity
    ----------
    O(2^|Q| * |Sigma| * cost of move) in the worst case.

    References
    ----------
    Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
    Languages, and Computation (subset construction).
    """
    ordered = sorted_states(symbols)
    states = {initial}
    transitions: Dict[Subset, Dict[str, Subset]] = {}
    queue = deque([initial])
    while queue:
        subset = queue.popleft()
        row = {}
        for symbol in ordered:
            target = move(subset, symbol)
            if target not in states:
                states.add(target)
                queue.append(target)
            row[symbol] = target
        transitions[subset] = row
    return states, transitions
