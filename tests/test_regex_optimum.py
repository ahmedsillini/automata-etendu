"""Lot 8: shortest regular expressions and the algebras behind them."""

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA
from automata_extensions.regex import Epsilon, parse_regex
from automata_extensions.regex.algebra import TextAlgebra, TreeAlgebra
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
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

EMPTY = "\u2205"

SAMPLES = [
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


def six_state_cycle():
    """Language (aaaaaa)*, with 6 states: more than 120 orders."""
    return ExtendedDFA(
        states={str(i) for i in range(6)},
        input_symbols={"a"},
        transitions={str(i): {"a": str((i + 1) % 6)} for i in range(6)},
        initial_state="0",
        final_states={"0"},
    )


def same_language(automaton, expression, max_length=5):
    rebuilt = ExtendedNFA.from_regex(
        expression, input_symbols=automaton.input_symbols
    )
    for word in all_words(sorted(automaton.input_symbols), max_length):
        assert rebuilt.accepts_input(word) == automaton.accepts_input(
            word
        ), (expression, word)


# ------------------------------------------------ documentation examples
def test_documentation_examples(d):
    assert d.to_regex_optimum() == "(b|ab*ab*a)*"
    assert d.to_regex_arden_optimum() == "(ab*ab*a|b)*"


def test_the_optimum_is_not_longer_than_the_verbose_version(d):
    assert len(d.to_regex_optimum()) <= len(d.to_regex())
    assert len(d.to_regex_arden_optimum()) <= len(d.to_regex_arden())


def test_the_order_of_resolution_gives_the_order_of_the_terms(d):
    assert d.to_regex(order=["1", "2", "0"]) == "((b|ab*ab*a))*"
    assert d.to_regex_arden(order=["1", "2", "0"]) == "((ab*ab*a|b))*"
    assert d.to_regex_arden(order=["0", "1", "2"]) == d.to_regex_arden()


# ------------------------------------------------------------- languages
@pytest.mark.parametrize("make", SAMPLES, ids=lambda f: f.__name__)
def test_optimum_expressions_keep_the_language(make):
    automaton = make()
    same_language(automaton, automaton.to_regex_optimum())
    same_language(automaton, automaton.to_regex_arden_optimum())


def test_optimum_expressions_of_the_fixtures(d, n):
    for automaton in (d, n):
        same_language(automaton, automaton.to_regex_optimum())
        same_language(automaton, automaton.to_regex_arden_optimum())


def test_small_exact_cases():
    assert a_star_partial().to_regex_optimum() == "a*"
    assert a_star_partial().to_regex_arden_optimum() == "a*"
    assert empty_language_ab().to_regex_optimum() == EMPTY
    assert empty_language_ab().to_regex_arden_optimum() == EMPTY
    assert epsilon_cycle_nfa().to_regex_optimum() == "()"
    assert epsilon_cycle_nfa().to_regex_arden_optimum() == "()"


# ----------------------------------------------------------- candidates
def test_every_permutation_is_tried_in_lexicographic_order(d):
    assert d._candidate_orders(120) == [
        ["0", "1", "2"],
        ["0", "2", "1"],
        ["1", "0", "2"],
        ["1", "2", "0"],
        ["2", "0", "1"],
        ["2", "1", "0"],
    ]


def test_four_orders_are_tried_when_there_are_too_many_permutations(d):
    assert d._candidate_orders(1) == [["0", "1", "2"], ["2", "1", "0"]]
    assert d.to_regex_optimum(max_orders=1) == "(b|ab*ab*a)*"
    assert d.to_regex_arden_optimum(max_orders=1) == "(ab*ab*a|b)*"


def test_six_states_use_the_four_heuristic_orders():
    automaton = six_state_cycle()
    assert len(automaton._candidate_orders(120)) <= 4
    same_language(automaton, automaton.to_regex_optimum(), 13)
    same_language(automaton, automaton.to_regex_arden_optimum(), 13)


def test_max_orders_must_be_positive(d):
    with pytest.raises(ValueError):
        d.to_regex_optimum(max_orders=0)
    with pytest.raises(ValueError):
        d.to_regex_arden_optimum(max_orders=0)


def test_optimum_does_not_modify_the_automaton(d):
    states, transitions = d.states, d.transitions
    d.to_regex_optimum()
    d.to_regex_arden_optimum()
    assert d.states == states
    assert d.transitions == transitions


def test_gnfa_does_not_offer_the_optimum_methods(pure_d):
    gnfa = ExtendedGNFA.from_dfa(pure_d)
    for method in (
        gnfa.to_regex_optimum,
        gnfa.to_regex_arden_optimum,
        gnfa.equation_system,
    ):
        with pytest.raises(NotImplementedError):
            method()


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot8_names_are_not_defined_by_the_library(cls):
    assert not hasattr(cls, "to_regex_optimum")
    assert not hasattr(cls, "to_regex_arden_optimum")
    assert not hasattr(cls, "animate")


# ---------------------------------------------------- simplify and algebras
def test_simplify_can_keep_the_order_of_the_terms():
    tree = parse_regex("c|b|a|b")
    assert str(tree.simplify(sort=False)) == "c|b|a"
    assert str(tree.simplify()) == "a|b|c"
    assert str(parse_regex("b|a").simplify(sort=False)) == "b|a"
    assert str(parse_regex("(b|a)*").simplify(sort=False)) == "(b|a)*"
    assert str(parse_regex("a|()|a").simplify(sort=False)) == "a|()"
    assert parse_regex("a**").simplify(sort=False) == parse_regex("a*")


def test_tree_algebra():
    a, b = TreeAlgebra.label("a"), TreeAlgebra.label("b")
    assert TreeAlgebra.union(None, a) == a
    assert TreeAlgebra.union(a, None) == a
    assert str(TreeAlgebra.union(b, a)) == "b|a"
    assert TreeAlgebra.union(a, a) == a
    assert TreeAlgebra.concat(None, a) is None
    assert TreeAlgebra.concat(TreeAlgebra.label(""), a) == a
    assert str(TreeAlgebra.concat(a, b)) == "ab"
    assert str(TreeAlgebra.star(a)) == "a*"
    assert str(TreeAlgebra.star(TreeAlgebra.union(a, b))) == "(a|b)*"
    assert TreeAlgebra.star(None) == Epsilon()
    assert TreeAlgebra.star(TreeAlgebra.star(a)) == TreeAlgebra.star(a)
    assert TreeAlgebra.render(None) == EMPTY
    assert TreeAlgebra.render(TreeAlgebra.label("")) == "()"


def test_text_algebra():
    assert TextAlgebra.label("ab") == "ab"
    assert TextAlgebra.union("a", "b") == "(a|b)"
    assert TextAlgebra.union(None, "b") == "b"
    assert TextAlgebra.concat("a", "") == "a"
    assert TextAlgebra.concat(None, "a") is None
    assert TextAlgebra.star("a") == "a*"
    assert TextAlgebra.star("(a|b)") == "((a|b))*"
    assert TextAlgebra.star(None) == ""
    assert TextAlgebra.render(None) == EMPTY
    assert TextAlgebra.render("") == "()"
    assert TextAlgebra.render("a*") == "a*"


def test_solve_with_the_tree_algebra(d):
    system = d.equation_system()
    text = system.solve()
    tree = system.solve(algebra=TreeAlgebra)
    assert TreeAlgebra.render(tree["0"]) == (
        "b*(ab*a(ab*ab*a|b)*ab*|())"
    )
    assert text["0"] == "b*(ab*a((ab*ab*a|b))*ab*|())"
