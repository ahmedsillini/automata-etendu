"""Sample automata shared by the lot 2 tests (all checkable by hand)."""

from automata_extensions.fa import ExtendedDFA

D_TRANSITIONS = {
    "0": {"a": "1", "b": "0"},
    "1": {"a": "2", "b": "1"},
    "2": {"a": "0", "b": "2"},
}


def d_with_finals(finals):
    """Same transitions as the fixture d, other final states."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions=D_TRANSITIONS,
        initial_state="0",
        final_states=finals,
    )


def d_renamed():
    """The fixture d with the states renamed x, y, z."""
    return ExtendedDFA(
        states={"x", "y", "z"},
        input_symbols={"a", "b"},
        transitions={
            "x": {"a": "y", "b": "x"},
            "y": {"a": "z", "b": "y"},
            "z": {"a": "x", "b": "z"},
        },
        initial_state="x",
        final_states={"x"},
    )


def d_bad_transition():
    """Like d, but state 2 loops on a instead of going back to 0."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "2", "b": "1"},
            "2": {"a": "2", "b": "2"},
        },
        initial_state="0",
        final_states={"0"},
    )


def a_star_partial():
    """Language a*, over {a, b}; the transition on b is missing."""
    return ExtendedDFA(
        states={"0"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "0"}},
        initial_state="0",
        final_states={"0"},
        allow_partial=True,
    )


def three_a_partial():
    """Language (aaa)*, over {a, b}; partial."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "0"}},
        initial_state="0",
        final_states={"0"},
        allow_partial=True,
    )


def even_b_dfa():
    """Words over {a, b} with an even number of b; complete."""
    return ExtendedDFA(
        states={"e", "o"},
        input_symbols={"a", "b"},
        transitions={
            "e": {"a": "e", "b": "o"},
            "o": {"a": "o", "b": "e"},
        },
        initial_state="e",
        final_states={"e"},
    )


def even_a_four_states():
    """Even number of a over {a}, with 4 states: 0 and 2 are equivalent."""
    return ExtendedDFA(
        states={"0", "1", "2", "3"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "2"},
            "2": {"a": "3"},
            "3": {"a": "0"},
        },
        initial_state="0",
        final_states={"0", "2"},
    )


def unreachable_state_dfa():
    """State 2 is unreachable. Language: even number of a."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a"},
        transitions={"0": {"a": "1"}, "1": {"a": "0"}, "2": {"a": "2"}},
        initial_state="0",
        final_states={"0"},
    )


def two_state_cycle():
    """Even number of a, with the two reachable states only."""
    return ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {"a": "1"}, "1": {"a": "0"}},
        initial_state="0",
        final_states={"0"},
    )


def empty_language_ab():
    """One state, no final state, over {a, b}. Language: empty."""
    return ExtendedDFA(
        states={"s"},
        input_symbols={"a", "b"},
        transitions={"s": {"a": "s", "b": "s"}},
        initial_state="s",
        final_states=set(),
    )


def ab_astar_dfa():
    """Language a b a*; q3 unreachable, q4 dead end; partial."""
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q4", "b": "q2"},
            "q2": {"a": "q2"},
            "q3": {"a": "q0"},
            "q4": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def prefix_not_closed():
    """Language {a}: not prefix-closed (the empty word is missing)."""
    return ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {"a": "1"}, "1": {}},
        initial_state="0",
        final_states={"1"},
        allow_partial=True,
    )


def prefix_closed_short():
    """Language {empty word, a, aa}: prefix-closed; partial."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a"},
        transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {}},
        initial_state="0",
        final_states={"0", "1", "2"},
        allow_partial=True,
    )


def prefix_closed_complete():
    """Language {empty word, a} with an explicit sink; complete."""
    return ExtendedDFA(
        states={"0", "1", "sink"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "sink"},
            "1": {"a": "sink", "b": "sink"},
            "sink": {"a": "sink", "b": "sink"},
        },
        initial_state="0",
        final_states={"0", "1"},
    )


def prefix_chain():
    """Final states 0, 1, 3; state 2 is not final. Not prefix-closed."""
    return ExtendedDFA(
        states={"0", "1", "2", "3"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "2", "b": "0"},
            "2": {"a": "3"},
            "3": {"a": "3"},
        },
        initial_state="0",
        final_states={"0", "1", "3"},
        allow_partial=True,
    )
