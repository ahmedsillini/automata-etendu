"""Lot 6: automaton to grammar, grammar to automaton, derivations."""

import inspect
import re

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import DerivationStep, Grammar
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
    empty_language_ab,
    even_b_dfa,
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

EPS = "\u03b5"

SAMPLES = [
    a_star_partial,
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


def same_words(first, second, alphabet, max_length=5):
    return all(
        first.accepts_input(word) == second.accepts_input(word)
        for word in all_words(alphabet, max_length)
    )


# ----------------------------------------------- to_grammar (item 55)
def test_to_grammar_documentation_example(d):
    grammar = d.to_grammar()
    assert type(grammar).__name__ == "Grammar"
    assert grammar.start == "0"
    assert grammar.variables == {"0", "1", "2"}
    assert grammar.terminals == {"a", "b"}
    assert grammar.is_right_linear()
    assert grammar.productions["0"] == (("a", "1"), ("b", "0"), ())
    assert str(grammar) == (
        "0 -> a1 | b0 | " + EPS + "\n1 -> a2 | b1\n2 -> a0 | b2"
    )


def test_to_grammar_of_an_nfa_with_epsilon_transitions(n):
    grammar = n.to_grammar()
    assert grammar.start == "p"
    assert str(grammar) == (
        "p -> r | ap | aq\nq -> bq | " + EPS + "\nr -> ar | " + EPS
    )
    assert grammar.productions["p"] == (("r",), ("a", "p"), ("a", "q"))


def test_to_grammar_of_a_partial_dfa():
    grammar = ab_astar_dfa().to_grammar()
    assert grammar.start == "q0"
    assert grammar.productions["q4"] == ()
    assert grammar.productions["q2"] == (("a", "q2"), ())
    assert grammar.productions["q1"] == (("a", "q4"), ("b", "q2"))


def test_to_grammar_avoids_names_that_are_terminals():
    automaton = ExtendedDFA(
        states={"a"},
        input_symbols={"a"},
        transitions={"a": {"a": "a"}},
        initial_state="a",
        final_states={"a"},
    )
    grammar = automaton.to_grammar()
    assert grammar.variables == {"a'"}
    assert grammar.terminals == {"a"}
    rebuilt = ExtendedNFA.from_grammar(grammar)
    assert same_words(rebuilt, automaton, "a")


def test_to_grammar_names_of_set_states_have_no_space(n):
    grammar = n.determinize().to_grammar()
    assert all(" " not in variable for variable in grammar.variables)
    assert "{p,r}" in grammar.variables
    assert "{}" in grammar.variables


def test_to_grammar_does_not_modify_the_automaton(d):
    states, transitions = d.states, d.transitions
    d.to_grammar()
    d.derivation_tree("aaa")
    assert d.states == states
    assert d.transitions == transitions


# ------------------------------------------- derivation_tree (item 56)
def test_derivation_tree_documentation_example(d):
    step = d.derivation_tree("aaa")
    assert isinstance(step, DerivationStep)
    assert (step.word(), step.sequence()) == (
        "aaa",
        "0 => a1 => aa2 => aaa0 => aaa",
    )
    assert len(step.steps()) == 5
    assert step.rules() == [
        ("0", ("a", "1")),
        ("1", ("a", "2")),
        ("2", ("a", "0")),
        ("0", ()),
    ]


def test_derivation_tree_of_the_empty_word(d):
    step = d.derivation_tree("")
    assert step.sequence() == "0 => " + EPS
    assert step.word() == ""


def test_derivation_tree_on_an_nfa(n):
    assert n.derivation_tree("ab").sequence() == "p => aq => abq => ab"
    assert n.derivation_tree("").sequence() == "p => r => " + EPS
    assert n.derivation_tree("aa").word() == "aa"


def test_derivation_tree_rejects_words_the_automaton_rejects(d, n):
    with pytest.raises(ValueError):
        d.derivation_tree("a")
    with pytest.raises(ValueError):
        n.derivation_tree("b")


def test_derivation_tree_agrees_with_acceptance(d, n):
    automata = [make() for make in SAMPLES] + [d, n]
    for automaton in automata:
        for word in all_words(sorted(automaton.input_symbols), 4):
            if automaton.accepts_input(word):
                step = automaton.derivation_tree(word)
                assert step.word() == word
                assert step.is_complete()
            else:
                with pytest.raises(ValueError):
                    automaton.derivation_tree(word)


# ---------------------------------------- from_grammar (item 55)
def test_from_grammar_string_documentation_example():
    nfa = ExtendedNFA.from_grammar_string("S -> aS | b")
    assert type(nfa) is ExtendedNFA
    assert nfa.states == {"S", "final"}
    assert nfa.initial_state == "S"
    assert nfa.final_states == {"final"}
    assert dict(nfa.transitions["S"]) == {
        "a": frozenset({"S"}),
        "b": frozenset({"final"}),
    }
    # Documentation v1 prints False for "aab", but the grammar generates
    # a*b, so the word is accepted.
    assert nfa.accepts_input("aab") is True
    for word in all_words("ab", 5):
        assert nfa.accepts_input(word) == (re.fullmatch("a*b", word) is not None)


def test_from_grammar_with_several_variables_and_epsilon():
    nfa = ExtendedNFA.from_grammar_string("S -> aS | bA\nA -> bA | " + EPS)
    assert nfa.final_states == {"final", "A"}
    for word in all_words("ab", 5):
        assert nfa.accepts_input(word) == (re.fullmatch("a*b+", word) is not None)


def test_from_grammar_with_unit_productions():
    nfa = ExtendedNFA.from_grammar_string("S -> A | b\nA -> aA | eps")
    assert dict(nfa.transitions["S"])[""] == {"A"}
    for word in all_words("ab", 5):
        assert nfa.accepts_input(word) == (re.fullmatch("a*|b", word) is not None)


def test_from_grammar_with_several_terminals_in_a_production():
    nfa = ExtendedNFA.from_grammar_string("S -> abS | c")
    assert len(nfa.states) == 3
    assert ("S", 0, 1) in nfa.states
    assert nfa.input_symbols == {"a", "b", "c"}
    for word in all_words("abc", 5):
        assert nfa.accepts_input(word) == (re.fullmatch("(ab)*c", word) is not None)


def test_from_grammar_chooses_a_fresh_accepting_state():
    nfa = ExtendedNFA.from_grammar_string("final -> a final | b")
    assert "final'" in nfa.states
    assert nfa.accepts_input("aab")


def test_from_grammar_refuses_grammars_that_are_not_regular():
    with pytest.raises(ValueError):
        ExtendedNFA.from_grammar_string("S -> aSb | eps")
    with pytest.raises(ValueError):
        ExtendedNFA.from_grammar_string("S -> Sa | b")


def test_from_grammar_accepts_a_grammar_object():
    grammar = Grammar({"S": [("a", "S"), ()]}, "S")
    nfa = ExtendedNFA.from_grammar(grammar)
    assert nfa.accepts_input("")
    assert nfa.accepts_input("aaa")
    assert nfa.final_states == {"final", "S"}


# ------------------------------------------------------------ round trips
@pytest.mark.parametrize("make", SAMPLES, ids=lambda f: f.__name__)
def test_automaton_grammar_automaton_round_trip(make):
    automaton = make()
    grammar = automaton.to_grammar()
    rebuilt = ExtendedNFA.from_grammar(grammar)
    assert rebuilt.input_symbols == automaton.input_symbols
    assert same_words(rebuilt, automaton, sorted(automaton.input_symbols))


def test_round_trip_on_the_fixtures(d, n):
    for automaton in (d, n, d.minimize(), n.determinize()):
        rebuilt = ExtendedNFA.from_grammar(automaton.to_grammar())
        assert same_words(rebuilt, automaton, "ab")


def test_grammar_text_round_trip(d, n):
    for automaton in (d, n, d.minimize()):
        grammar = automaton.to_grammar()
        assert Grammar.from_string(str(grammar)) == grammar


# ------------------------------------------------------ library names
LOT6_NAMES = [
    "to_grammar",
    "derivation_tree",
    "from_grammar",
    "from_grammar_string",
]


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot6_names_are_not_defined_by_the_library(cls):
    assert [name for name in LOT6_NAMES if hasattr(cls, name)] == []


def test_from_grammar_is_a_classmethod():
    assert inspect.ismethod(ExtendedNFA.from_grammar)
    assert inspect.ismethod(ExtendedNFA.from_grammar_string)
