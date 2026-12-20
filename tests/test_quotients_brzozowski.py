"""Lot 4: quotients by a word and Brzozowski minimisation."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
    empty_language_ab,
    even_a_four_states,
    unreachable_state_dfa,
)
from nfa_samples import (
    all_words,
    chain_epsilon_nfa,
    ends_with_ab_dfa,
    ends_with_ab_nfa,
    epsilon_cycle_nfa,
    same_language,
    universal_dfa,
)

CUTS = ["", "a", "b", "ab", "ba", "aab"]


def check_left_quotients(automaton):
    for cut in CUTS:
        quotient = automaton.left_quotient_word(cut)
        for rest in all_words("ab", 4):
            expected = automaton.accepts_input(cut + rest)
            assert quotient.accepts_input(rest) == expected, (cut, rest)


def check_right_quotients(automaton):
    for cut in CUTS:
        quotient = automaton.right_quotient_word(cut)
        for rest in all_words("ab", 4):
            expected = automaton.accepts_input(rest + cut)
            assert quotient.accepts_input(rest) == expected, (cut, rest)


# --------------------------------------------------------- left (47)
def test_left_quotient_on_the_documentation_fixture(d):
    quotient = d.left_quotient_word("a")
    assert type(quotient) is ExtendedDFA
    assert quotient.accepts_input("aa") is True
    assert quotient.initial_state == "1"
    assert quotient.states == d.states


def test_left_quotient_matches_the_definition_on_dfas(d):
    check_left_quotients(d)
    check_left_quotients(ends_with_ab_dfa())
    check_left_quotients(a_star_partial())
    check_left_quotients(ab_astar_dfa())


def test_left_quotient_matches_the_definition_on_nfas(n):
    check_left_quotients(n)
    check_left_quotients(ends_with_ab_nfa())


def test_left_quotient_of_an_nfa_uses_a_new_initial_state(n):
    quotient = n.left_quotient_word("a")
    assert type(quotient) is ExtendedNFA
    assert quotient.initial_state == "init"
    assert quotient.transitions["init"][""] == {"p", "q", "r"}
    assert quotient.states == n.states | {"init"}
    start = n.left_quotient_word("")
    assert start.transitions["init"][""] == {"p", "r"}


def test_left_quotient_when_the_run_dies():
    quotient = a_star_partial().left_quotient_word("b")
    assert quotient.states == {"0"}
    assert all(not quotient.accepts_input(w) for w in all_words("ab", 4))
    assert a_star_partial().left_quotient_word("aab").states == {"0"}


def test_left_quotient_of_an_nfa_when_no_state_is_reached(n):
    quotient = n.left_quotient_word("b")
    assert quotient.transitions["init"] == {}
    assert all(not quotient.accepts_input(w) for w in all_words("ab", 4))


def test_left_quotient_rejects_symbols_outside_the_alphabet(d, n):
    with pytest.raises(ValueError):
        d.left_quotient_word("ac")
    with pytest.raises(ValueError):
        n.left_quotient_word("ac")


def test_left_quotient_does_not_modify_the_original(d):
    initial = d.initial_state
    d.left_quotient_word("a")
    assert d.initial_state == initial


# -------------------------------------------------------- right (48)
def test_right_quotient_on_the_documentation_fixture(d):
    quotient = d.right_quotient_word("a")
    assert type(quotient) is ExtendedNFA
    assert quotient.accepts_input("aa") is True


def test_right_quotient_matches_the_definition(d, n):
    check_right_quotients(d)
    check_right_quotients(n)
    check_right_quotients(ends_with_ab_dfa())
    check_right_quotients(ends_with_ab_nfa())
    check_right_quotients(a_star_partial())


def test_right_quotient_rejects_symbols_outside_the_alphabet(d):
    with pytest.raises(ValueError):
        d.right_quotient_word("ac")


def test_right_quotient_does_not_modify_the_original(d):
    states = d.states
    d.right_quotient_word("a")
    assert d.states == states


# ------------------------------------------------------ Brzozowski (50)
def test_brzozowski_minimize_on_the_documentation_fixture(d):
    result = d.brzozowski_minimize()
    assert type(result) is ExtendedDFA
    assert result == d.minimize()
    assert len(result.states) == 3
    assert result.is_minimal()
    assert result.is_complete()
    assert result.is_isomorphic_to(d.minimize())


@pytest.mark.parametrize(
    "make, size",
    [
        (even_a_four_states, 2),
        (unreachable_state_dfa, 2),
        (ab_astar_dfa, 4),
        (a_star_partial, 2),
        (ends_with_ab_dfa, 3),
        (universal_dfa, 1),
        (empty_language_ab, 1),
    ],
    ids=lambda value: getattr(value, "__name__", str(value)),
)
def test_brzozowski_gives_the_minimal_complete_dfa(make, size):
    automaton = make()
    result = automaton.brzozowski_minimize()
    assert len(result.states) == size
    assert result.is_complete()
    assert result.is_minimal()
    assert result.is_isomorphic_to(automaton.minimize())
    assert same_language(result, automaton, sorted(automaton.input_symbols))


def test_brzozowski_on_nfas(n):
    for automaton, alphabet in (
        (n, "ab"),
        (ends_with_ab_nfa(), "ab"),
        (chain_epsilon_nfa(), "a"),
        (epsilon_cycle_nfa(), "a"),
    ):
        result = automaton.brzozowski_minimize()
        assert type(result) is ExtendedDFA
        assert result.is_minimal()
        assert result.is_isomorphic_to(automaton.determinize().minimize())
        assert same_language(result, automaton, alphabet)
    assert len(ends_with_ab_nfa().brzozowski_minimize().states) == 3
    assert len(chain_epsilon_nfa().brzozowski_minimize().states) == 1
    assert len(epsilon_cycle_nfa().brzozowski_minimize().states) == 2


def test_brzozowski_of_the_empty_language():
    result = empty_language_ab().brzozowski_minimize()
    assert result.states == {frozenset()}
    assert result.final_states == frozenset()
    assert result.is_empty()


def test_brzozowski_of_the_universal_language():
    result = universal_dfa().brzozowski_minimize()
    assert len(result.final_states) == 1
    assert result.is_universal()


def test_brzozowski_does_not_modify_the_original(d):
    states = d.states
    d.brzozowski_minimize()
    assert d.states == states
