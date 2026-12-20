"""Shared fixtures: d and n exactly as in the documentation v1."""

import pytest
from automata.fa.dfa import DFA

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def d():
    """DFA on {a,b}: number of a is a multiple of 3 (initial 0, final 0)."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "2", "b": "1"},
            "2": {"a": "0", "b": "2"},
        },
        initial_state="0",
        final_states={"0"},
    )


@pytest.fixture
def n():
    """NFA with three states p, q, r and one epsilon-transition."""
    return ExtendedNFA(
        states={"p", "q", "r"},
        input_symbols={"a", "b"},
        transitions={
            "p": {"a": {"p", "q"}, "": {"r"}},
            "q": {"b": {"q"}},
            "r": {"a": {"r"}},
        },
        initial_state="p",
        final_states={"q", "r"},
    )


@pytest.fixture
def pure_d():
    """Same automaton as d, built with the untouched automata-lib class."""
    return DFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "2", "b": "1"},
            "2": {"a": "0", "b": "2"},
        },
        initial_state="0",
        final_states={"0"},
    )
