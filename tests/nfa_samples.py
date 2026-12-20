"""NFA and DFA samples of the lot 3 tests (all checkable by hand)."""

import itertools

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


def all_words(alphabet, max_length):
    """Yield every word over ``alphabet`` of length 0 to ``max_length``."""
    for length in range(max_length + 1):
        for letters in itertools.product(alphabet, repeat=length):
            yield "".join(letters)


def same_language(first, second, alphabet, max_length=5):
    """Compare two automata on every short word."""
    return all(
        first.accepts_input(word) == second.accepts_input(word)
        for word in all_words(alphabet, max_length)
    )


def ends_with_ab_nfa():
    """Classic NFA for the words ending with ab."""
    return ExtendedNFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": {"0", "1"}, "b": {"0"}},
            "1": {"b": {"2"}},
            "2": {},
        },
        initial_state="0",
        final_states={"2"},
    )


def ends_with_ab_dfa():
    """DFA for the words ending with ab."""
    return ExtendedDFA(
        states={"s0", "s1", "s2"},
        input_symbols={"a", "b"},
        transitions={
            "s0": {"a": "s1", "b": "s0"},
            "s1": {"a": "s1", "b": "s2"},
            "s2": {"a": "s1", "b": "s0"},
        },
        initial_state="s0",
        final_states={"s2"},
    )


def chain_epsilon_nfa():
    """p -eps-> q -eps-> r, r loops on a, r final. Language: a*."""
    return ExtendedNFA(
        states={"p", "q", "r"},
        input_symbols={"a"},
        transitions={
            "p": {"": {"q"}},
            "q": {"": {"r"}},
            "r": {"a": {"r"}},
        },
        initial_state="p",
        final_states={"r"},
    )


def epsilon_cycle_nfa():
    """Only an epsilon-cycle. Language: the empty word."""
    return ExtendedNFA(
        states={"s", "t"},
        input_symbols={"a"},
        transitions={"s": {"": {"t"}}, "t": {"": {"s"}}},
        initial_state="s",
        final_states={"t"},
    )


def deterministic_nfa():
    """An NFA object whose transitions are deterministic."""
    return ExtendedNFA(
        states={"p", "q"},
        input_symbols={"a", "b"},
        transitions={"p": {"a": {"q"}, "b": {"p"}}, "q": {}},
        initial_state="p",
        final_states={"q"},
    )


def universal_dfa():
    """Two final states that swap on every symbol: accepts every word."""
    return ExtendedDFA(
        states={"x", "y"},
        input_symbols={"a", "b"},
        transitions={
            "x": {"a": "y", "b": "y"},
            "y": {"a": "x", "b": "x"},
        },
        initial_state="x",
        final_states={"x", "y"},
    )
