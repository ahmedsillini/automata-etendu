"""Lot 3: determinism, epsilon, determinisation, reverse, universality."""

import re

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from dfa_samples import a_star_partial, empty_language_ab, two_state_cycle
from nfa_samples import (
    all_words,
    chain_epsilon_nfa,
    deterministic_nfa,
    ends_with_ab_dfa,
    ends_with_ab_nfa,
    epsilon_cycle_nfa,
    same_language,
    universal_dfa,
)


def n_language(word):
    """Language of the fixture n: a*, or a+ b*."""
    return re.fullmatch("a*b*", word) is not None and (
        "a" in word or "b" not in word
    )


# ---------------------------------------------------- determinism (33)
def test_is_deterministic(d, n):
    assert d.is_deterministic() is True
    assert a_star_partial().is_deterministic()
    assert deterministic_nfa().is_deterministic()
    assert n.is_deterministic() is False
    assert ends_with_ab_nfa().is_deterministic() is False
    assert epsilon_cycle_nfa().is_deterministic() is False


# ------------------------------------------------- epsilon closure (34)
def test_epsilon_closure_on_the_documentation_fixture(n):
    assert sorted(n.epsilon_closure("p")) == ["p", "r"]
    assert sorted(n.epsilon_closure_of_set({"p"})) == ["p", "r"]
    assert n.epsilon_closure("q") == {"q"}
    assert n.epsilon_closure("r") == {"r"}
    assert n.epsilon_closure_of_set({"q", "p"}) == {"p", "q", "r"}
    assert n.epsilon_closure_of_set(set()) == frozenset()
    assert isinstance(n.epsilon_closure("p"), frozenset)


def test_epsilon_closure_follows_chains_and_cycles():
    chain = chain_epsilon_nfa()
    assert chain.epsilon_closure("p") == {"p", "q", "r"}
    assert chain.epsilon_closure("q") == {"q", "r"}
    cycle = epsilon_cycle_nfa()
    assert cycle.epsilon_closure("s") == {"s", "t"}
    assert cycle.epsilon_closure("t") == {"s", "t"}


def test_epsilon_closure_of_a_deterministic_nfa():
    automaton = deterministic_nfa()
    assert automaton.epsilon_closure("p") == {"p"}
    assert automaton.epsilon_closure_of_set({"p", "q"}) == {"p", "q"}


def test_epsilon_closure_rejects_unknown_states(n):
    with pytest.raises(ValueError):
        n.epsilon_closure("zz")
    with pytest.raises(ValueError):
        n.epsilon_closure_of_set({"p", "zz"})


# ------------------------------------------------- determinisation (35)
def test_determinize_the_documentation_fixture(n):
    dfa = n.determinize()
    assert type(dfa) is ExtendedDFA
    assert dfa.accepts_input("a") is True
    assert dfa.states == {
        frozenset({"p", "r"}),
        frozenset({"p", "q", "r"}),
        frozenset({"q"}),
        frozenset(),
    }
    assert dfa.initial_state == frozenset({"p", "r"})
    assert dfa.final_states == {
        frozenset({"p", "r"}),
        frozenset({"p", "q", "r"}),
        frozenset({"q"}),
    }
    assert dfa.is_complete()
    assert dfa.is_deterministic()


def test_determinize_keeps_the_language(n):
    dfa = n.determinize()
    for word in all_words("ab", 5):
        assert dfa.accepts_input(word) == n.accepts_input(word)
        assert dfa.accepts_input(word) == n_language(word)


def test_to_dfa_is_an_alias_of_determinize(n):
    assert n.to_dfa().states == n.determinize().states
    assert n.to_dfa().accepts_input("a")


def test_determinize_ends_with_ab():
    dfa = ends_with_ab_nfa().determinize()
    assert dfa.states == {
        frozenset({"0"}),
        frozenset({"0", "1"}),
        frozenset({"0", "2"}),
    }
    assert dfa.final_states == {frozenset({"0", "2"})}
    for word in all_words("ab", 6):
        assert dfa.accepts_input(word) == word.endswith("ab")
    assert dfa.is_minimal()


def test_determinize_with_epsilon_chain_and_cycle():
    chain = chain_epsilon_nfa().determinize()
    assert chain.initial_state == {"p", "q", "r"}
    assert chain.accepts_input("")
    assert chain.accepts_input("aaaa")
    cycle = epsilon_cycle_nfa().determinize()
    assert cycle.accepts_input("")
    assert not cycle.accepts_input("a")


def test_determinize_does_not_modify_the_nfa(n):
    states = n.states
    n.determinize()
    assert n.states == states


# ------------------------------------------------ epsilon removal (37)
def test_remove_epsilon_transitions_on_the_documentation_fixture(n):
    result = n.remove_epsilon_transitions()
    assert type(result) is ExtendedNFA
    assert result.accepts_input("a") is True
    assert result.states == n.states
    assert dict(result.transitions["p"]) == {"a": frozenset({"p", "q", "r"})}
    assert dict(result.transitions["q"]) == {"b": frozenset({"q"})}
    assert dict(result.transitions["r"]) == {"a": frozenset({"r"})}
    assert result.final_states == {"p", "q", "r"}
    assert all("" not in row for row in result.transitions.values())
    assert result.is_deterministic() is False
    for word in all_words("ab", 5):
        assert result.accepts_input(word) == n.accepts_input(word)


def test_remove_epsilon_transitions_follows_chains():
    chain = chain_epsilon_nfa()
    result = chain.remove_epsilon_transitions()
    assert all("" not in row for row in result.transitions.values())
    assert result.final_states == {"p", "q", "r"}
    assert same_language(result, chain, "a")
    assert result.accepts_input("")


def test_remove_epsilon_transitions_of_an_epsilon_cycle():
    cycle = epsilon_cycle_nfa()
    result = cycle.remove_epsilon_transitions()
    assert result.final_states == {"s", "t"}
    assert result.accepts_input("")
    assert not result.accepts_input("a")


def test_eliminate_lambda_delegates_to_remove_epsilon_transitions(n):
    first = n.eliminate_lambda()
    second = n.remove_epsilon_transitions()
    assert first.input_parameters == second.input_parameters
    assert first.accepts_input("ab")


def test_remove_epsilon_transitions_on_an_nfa_without_epsilon():
    nfa = ends_with_ab_nfa()
    result = nfa.remove_epsilon_transitions()
    assert result is not nfa
    assert same_language(result, nfa, "ab", 6)


# ----------------------------------------------------------- reverse (36)
def test_reverse_on_the_documentation_fixture(d):
    reversed_d = d.reverse()
    assert type(reversed_d) is ExtendedNFA
    assert reversed_d.accepts_input("aaa") is True
    assert not reversed_d.accepts_input("aa")
    assert reversed_d.initial_state == "init"
    assert reversed_d.final_states == {"0"}


def test_reverse_of_ends_with_ab_is_starts_with_ba():
    mirrored = ends_with_ab_dfa().reverse()
    for word in all_words("ab", 5):
        assert mirrored.accepts_input(word) == word.startswith("ba")


def test_reverse_of_an_nfa_with_epsilon_transitions(n):
    mirrored = n.reverse()
    for word in all_words("ab", 5):
        assert n.accepts_input(word) == n_language(word)
        assert mirrored.accepts_input(word) == n_language(word[::-1])


def test_reverse_twice_gives_the_original_language(n):
    again = n.reverse().reverse()
    assert same_language(again, n, "ab")


def test_reverse_chooses_a_fresh_initial_name():
    automaton = ExtendedDFA(
        states={"init"},
        input_symbols={"a"},
        transitions={"init": {"a": "init"}},
        initial_state="init",
        final_states={"init"},
    )
    mirrored = automaton.reverse()
    assert mirrored.initial_state == "init'"
    assert mirrored.accepts_input("aaa")


def test_reverse_of_the_empty_language():
    mirrored = empty_language_ab().reverse()
    assert all(not mirrored.accepts_input(w) for w in all_words("ab", 4))


def test_reverse_is_composable_with_determinize_and_minimize(d):
    result = d.reverse().determinize().minimize()
    assert result.is_equivalent(d)
    assert result.is_isomorphic_to(d.minimize())
    assert result.is_minimal()


def test_reverse_does_not_modify_the_original(d):
    states = d.states
    d.reverse()
    assert d.states == states


# ------------------------------------------------------ universality (38)
def test_is_universal(d):
    assert universal_dfa().is_universal() is True
    assert d.is_universal() is False
    assert a_star_partial().is_universal() is False
    assert empty_language_ab().is_universal() is False
    assert empty_language_ab().complement().is_universal() is True
    assert d.complement().is_universal() is False
    assert two_state_cycle().is_universal() is False


def test_is_universal_agrees_with_the_words(d):
    for automaton in (universal_dfa(), d, d.complement()):
        expected = all(automaton.accepts_input(w) for w in all_words("ab", 5))
        if automaton.is_universal():
            assert expected


# -------------------------------------------------- NFA trace (16)
def test_nfa_execution_trace(n):
    assert n.execution_trace("ab") == [
        (frozenset({"p", "r"}), "a", frozenset({"p", "q", "r"})),
        (frozenset({"p", "q", "r"}), "b", frozenset({"q"})),
    ]
    assert n.execution_trace("") == []


def test_nfa_execution_trace_keeps_the_dead_run_visible(n):
    assert n.execution_trace("ba") == [
        (frozenset({"p", "r"}), "b", frozenset()),
        (frozenset(), "a", frozenset()),
    ]


def test_nfa_execution_trace_rejects_unknown_symbols(n):
    with pytest.raises(ValueError):
        n.execution_trace("ac")


# ------------------------------------------------------ library names
LOT3_NAMES = [
    "is_deterministic",
    "epsilon_closure",
    "epsilon_closure_of_set",
    "determinize",
    "to_dfa",
    "remove_epsilon_transitions",
    "is_universal",
    "execution_trace",
    "dot",
    "tikz",
    "latex",
    "graph",
    "svg",
    "png",
    "pdf",
]


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot3_names_are_not_defined_by_the_library(cls):
    assert [name for name in LOT3_NAMES if hasattr(cls, name)] == []
