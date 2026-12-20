"""Lot 5: from_regex (Thompson), to_regex and to_regex_arden."""

import inspect
import re

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA
from automata_extensions.regex import RegexSyntaxError
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
    d_with_finals,
    empty_language_ab,
    even_b_dfa,
    three_a_partial,
)
from nfa_samples import (
    all_words,
    chain_epsilon_nfa,
    deterministic_nfa,
    ends_with_ab_dfa,
    ends_with_ab_nfa,
    epsilon_cycle_nfa,
    universal_dfa,
)

REGEXES = [
    "(a|b)*a",
    "aa",
    "ab",
    "a",
    "b",
    "(a|b)*b",
    "a*b*",
    "(ab)*",
    "a?b+",
    "()",
    "a|()",
    "(a|b)(a|b)",
    "(a|ab)*b",
    "a(a|b)*a|b",
    "(aa|b)*",
    "((a|b)(a|b))*",
    "(a*b*)*",
]

FACTORIES = [
    lambda: d_with_finals({"0"}),
    a_star_partial,
    three_a_partial,
    ab_astar_dfa,
    empty_language_ab,
    even_b_dfa,
    ends_with_ab_dfa,
    ends_with_ab_nfa,
    chain_epsilon_nfa,
    epsilon_cycle_nfa,
    universal_dfa,
    deterministic_nfa,
]


def same_language(automaton, expression):
    """The expression and the automaton accept the same short words."""
    rebuilt = ExtendedNFA.from_regex(
        expression, input_symbols=automaton.input_symbols
    )
    alphabet = sorted(automaton.input_symbols)
    for word in all_words(alphabet, 5):
        assert rebuilt.accepts_input(word) == automaton.accepts_input(
            word
        ), (expression, word)


# ------------------------------------------------- Thompson (item 51)
def test_from_regex_documentation_example():
    nfa = ExtendedNFA.from_regex("(a|b)*a", input_symbols={"a", "b"})
    assert type(nfa) is ExtendedNFA
    assert nfa.accepts_input("aba") is True
    assert not nfa.accepts_input("ab")


def test_from_regex_single_symbol():
    nfa = ExtendedNFA.from_regex("a")
    assert nfa.states == {0, 1}
    assert nfa.initial_state == 0
    assert nfa.final_states == {1}
    assert dict(nfa.transitions[0]) == {"a": frozenset({1})}
    assert nfa.input_symbols == {"a"}


def test_from_regex_state_counts():
    assert len(ExtendedNFA.from_regex("a|b").states) == 6
    assert len(ExtendedNFA.from_regex("a*").states) == 4
    assert len(ExtendedNFA.from_regex("ab").states) == 4
    assert len(ExtendedNFA.from_regex("(a|b)*a").states) == 10


@pytest.mark.parametrize("pattern", REGEXES)
def test_from_regex_agrees_with_python(pattern):
    nfa = ExtendedNFA.from_regex(pattern, input_symbols={"a", "b"})
    for word in all_words("ab", 5):
        expected = re.fullmatch(pattern, word) is not None
        assert nfa.accepts_input(word) == expected, word


@pytest.mark.parametrize("pattern", REGEXES)
def test_thompson_invariants(pattern):
    nfa = ExtendedNFA.from_regex(pattern, input_symbols={"a", "b"})
    assert len(nfa.final_states) == 1
    (final,) = nfa.final_states
    assert dict(nfa.transitions.get(final, {})) == {}
    for row in nfa.transitions.values():
        for targets in row.values():
            assert nfa.initial_state not in targets


def test_from_regex_alphabet():
    assert ExtendedNFA.from_regex("a|b").input_symbols == {"a", "b"}
    wider = ExtendedNFA.from_regex("a", input_symbols={"a", "b"})
    assert wider.input_symbols == {"a", "b"}
    with pytest.raises(Exception):
        ExtendedNFA.from_regex("ab", input_symbols={"a"})


def test_from_regex_empty_language_and_empty_word():
    empty = ExtendedNFA.from_regex("\u2205", input_symbols={"a"})
    assert all(not empty.accepts_input(w) for w in all_words("a", 4))
    word = ExtendedNFA.from_regex("()", input_symbols={"a"})
    assert word.accepts_input("")
    assert not word.accepts_input("a")


def test_from_regex_escapes():
    nfa = ExtendedNFA.from_regex(r"\*a", input_symbols={"*", "a"})
    assert nfa.accepts_input("*a")
    assert not nfa.accepts_input("a")


def test_from_regex_reports_syntax_errors():
    with pytest.raises(RegexSyntaxError):
        ExtendedNFA.from_regex("(a")


def test_from_regex_leaves_unknown_operators_to_the_library():
    nfa = ExtendedNFA.from_regex("a&b", input_symbols={"a", "b"})
    assert not nfa.accepts_input("")
    assert not nfa.accepts_input("a")
    assert not nfa.accepts_input("b")
    wildcard = ExtendedNFA.from_regex("a.b", input_symbols={"a", "b"})
    assert isinstance(wildcard, NFA)
    assert wildcard.input_symbols == {"a", "b"}


def test_from_regex_signature_matches_the_library():
    ours = inspect.signature(ExtendedNFA.from_regex)
    theirs = inspect.signature(NFA.from_regex)
    assert list(ours.parameters) == list(theirs.parameters)
    assert [p.kind for p in ours.parameters.values()] == [
        p.kind for p in theirs.parameters.values()
    ]


# --------------------------------------------- state elimination (39, 53)
def test_to_regex_documentation_example(d):
    assert d.to_regex() == "(b*|b*ab*a((b|ab*ab*a))*ab*)"


def test_to_regex_small_exact_cases():
    assert a_star_partial().to_regex() == "a*"
    assert three_a_partial().to_regex() == "(()|aa(aaa)*a)"
    assert empty_language_ab().to_regex() == "\u2205"
    assert epsilon_cycle_nfa().to_regex() == "()"


@pytest.mark.parametrize("make", FACTORIES, ids=lambda f: f.__name__)
def test_to_regex_keeps_the_language(make):
    automaton = make()
    expression = automaton.to_regex()
    assert isinstance(expression, str)
    same_language(automaton, expression)


def test_to_regex_on_the_nfa_fixture(n):
    same_language(n, n.to_regex())


def test_to_regex_order(d):
    for order in (["2", "1", "0"], ["1", "0", "2"], ("0", "2", "1")):
        same_language(d, d.to_regex(order=order))
    assert d.to_regex(order=["0", "1", "2"]) == d.to_regex()
    for bad in (["0", "1"], ["0", "1", "1"], ["0", "1", "9"], []):
        with pytest.raises(ValueError):
            d.to_regex(order=bad)


def test_to_regex_escapes_operator_symbols():
    star = ExtendedDFA(
        states={"s"},
        input_symbols={"*"},
        transitions={"s": {"*": "s"}},
        initial_state="s",
        final_states={"s"},
    )
    assert star.to_regex() == "(\\*)*"
    same_language(star, star.to_regex())
    bar = ExtendedDFA(
        states={"s", "t"},
        input_symbols={"|", "a"},
        transitions={
            "s": {"|": "t", "a": "s"},
            "t": {"|": "t", "a": "t"},
        },
        initial_state="s",
        final_states={"t"},
    )
    assert "\\|" in bar.to_regex()
    same_language(bar, bar.to_regex())


def test_to_regex_does_not_modify_the_automaton(d):
    states, transitions = d.states, d.transitions
    d.to_regex()
    d.to_regex_arden()
    assert d.states == states
    assert d.transitions == transitions


# ----------------------------------------------------- Arden (item 54)
def test_to_regex_arden_documentation_example(d):
    assert d.to_regex_arden() == "b*(ab*a((ab*ab*a|b))*ab*|())"


def test_to_regex_arden_small_exact_cases():
    assert a_star_partial().to_regex_arden() == "a*"
    assert three_a_partial().to_regex_arden() == "(aa(aaa)*a|())"
    assert empty_language_ab().to_regex_arden() == "\u2205"
    assert epsilon_cycle_nfa().to_regex_arden() == "()"


@pytest.mark.parametrize("make", FACTORIES, ids=lambda f: f.__name__)
def test_to_regex_arden_keeps_the_language(make):
    automaton = make()
    expression = automaton.to_regex_arden()
    assert isinstance(expression, str)
    same_language(automaton, expression)


def test_to_regex_arden_on_the_nfa_fixture(n):
    same_language(n, n.to_regex_arden())


def test_to_regex_arden_order(d):
    for order in (["2", "1", "0"], ["1", "0", "2"]):
        same_language(d, d.to_regex_arden(order=order))
    for bad in (["0", "1"], ["0", "1", "1"], ["0", "1", "9"]):
        with pytest.raises(ValueError):
            d.to_regex_arden(order=bad)


def test_the_two_methods_give_equivalent_expressions(d):
    first = ExtendedNFA.from_regex(d.to_regex(), input_symbols={"a", "b"})
    second = ExtendedNFA.from_regex(
        d.to_regex_arden(), input_symbols={"a", "b"}
    )
    assert first.determinize().is_equivalent(second.determinize())


# --------------------------------------------------------------- GNFA
def test_gnfa_keeps_the_library_to_regex(pure_d):
    gnfa = ExtendedGNFA.from_dfa(pure_d)
    assert gnfa.to_regex() == "(ab*ab*a|b)*"
    with pytest.raises(NotImplementedError):
        gnfa.to_regex_arden()


def test_gnfa_to_regex_signature_matches_the_library():
    ours = inspect.signature(ExtendedGNFA.to_regex)
    theirs = inspect.signature(GNFA.to_regex)
    assert list(ours.parameters) == list(theirs.parameters)


# ------------------------------------------------------ library names
@pytest.mark.parametrize("cls", [DFA, NFA], ids=lambda c: c.__name__)
def test_lot5_names_are_not_defined_by_the_library(cls):
    assert not hasattr(cls, "to_regex")
    assert not hasattr(cls, "to_regex_arden")


def test_lot5_names_on_gnfa():
    assert not hasattr(GNFA, "to_regex_arden")
