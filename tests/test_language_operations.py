"""Lot 4: union, intersection, difference, concatenation, star."""

import inspect
import re

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from dfa_samples import (
    a_star_partial,
    even_a_four_states,
    even_b_dfa,
    three_a_partial,
)
from nfa_samples import all_words, chain_epsilon_nfa, ends_with_ab_nfa


def n_language(word):
    """Language of the fixture n: a*, or a+ b*."""
    return re.fullmatch("a*b*", word) is not None and (
        "a" in word or "b" not in word
    )


def check(automaton, predicate, alphabet="ab", max_length=5):
    """The automaton accepts exactly the short words satisfying predicate."""
    for word in all_words(alphabet, max_length):
        assert automaton.accepts_input(word) == predicate(word), word


def a_multiple_of_3(word):
    return word.count("a") % 3 == 0


def b_even(word):
    return word.count("b") % 2 == 0


# ----------------------------------------------- DFA operations (42, 43, 44)
def test_union_of_two_dfas(d):
    result = d.union(even_b_dfa())
    assert type(result) is ExtendedDFA
    assert result.is_complete()
    check(result, lambda w: a_multiple_of_3(w) or b_even(w))


def test_intersection_of_two_dfas(d):
    result = d.intersection(even_b_dfa())
    assert type(result) is ExtendedDFA
    assert result.is_complete()
    assert len(result.states) == 6
    check(result, lambda w: a_multiple_of_3(w) and b_even(w))


def test_difference_of_two_dfas(d):
    result = d.difference(even_b_dfa())
    assert type(result) is ExtendedDFA
    assert result.is_complete()
    check(result, lambda w: a_multiple_of_3(w) and not b_even(w))


def test_operations_complete_partial_dfas_first():
    a_star, three_a = a_star_partial(), three_a_partial()
    union = a_star.union(three_a)
    inter = a_star.intersection(three_a)
    diff = a_star.difference(three_a)
    empty = three_a.difference(a_star)
    for result in (union, inter, diff, empty):
        assert type(result) is ExtendedDFA
        assert result.is_complete()
    check(union, lambda w: "b" not in w)
    check(inter, lambda w: "b" not in w and len(w) % 3 == 0)
    check(diff, lambda w: "b" not in w and len(w) % 3 != 0)
    check(empty, lambda w: False)
    assert empty.is_empty()


def test_operations_accept_a_plain_library_dfa(d, pure_d):
    assert d.intersection(pure_d).is_equivalent(d)
    assert d.union(pure_d).is_equivalent(d)
    assert d.difference(pure_d).is_empty()


def test_operations_do_not_modify_their_operands(d):
    other = even_b_dfa()
    states_d, states_other = d.states, other.states
    d.union(other)
    d.intersection(other)
    d.difference(other)
    assert d.states == states_d
    assert other.states == states_other


def test_options_are_keyword_only_like_in_the_library(d):
    with pytest.raises(TypeError):
        d.union(even_b_dfa(), True)
    with pytest.raises(TypeError):
        d.intersection(even_b_dfa(), True)
    with pytest.raises(TypeError):
        d.difference(even_b_dfa(), True)


@pytest.mark.parametrize("name", ["union", "intersection", "difference"])
def test_minify_and_retain_names(d, name):
    other = even_b_dfa()
    predicates = {
        "union": lambda w: a_multiple_of_3(w) or b_even(w),
        "intersection": lambda w: a_multiple_of_3(w) and b_even(w),
        "difference": lambda w: a_multiple_of_3(w) and not b_even(w),
    }
    method = getattr(d, name)
    minimal = method(other, minify=True)
    assert minimal.is_minimal()
    assert minimal.is_complete()
    assert all(isinstance(state, frozenset) for state in minimal.states)
    check(minimal, predicates[name])
    named = method(other, minify=True, retain_names=True)
    assert all(isinstance(state, tuple) for state in named.states)
    check(named, predicates[name])


def test_operations_refuse_different_alphabets(d):
    other = even_a_four_states()
    with pytest.raises(ValueError):
        d.union(other)
    with pytest.raises(ValueError):
        d.intersection(other)
    with pytest.raises(ValueError):
        d.difference(other)


def test_dfa_operations_refuse_an_nfa(d, n):
    with pytest.raises(TypeError):
        d.union(n)
    with pytest.raises(TypeError):
        d.intersection(n)
    with pytest.raises(TypeError):
        d.difference(n)


# ------------------------------------- operators and non-regression (DFA)
def test_operators_use_the_new_methods(d):
    other = even_b_dfa()
    check(d & other, lambda w: a_multiple_of_3(w) and b_even(w))
    check(d | other, lambda w: a_multiple_of_3(w) or b_even(w))
    check(d - other, lambda w: a_multiple_of_3(w) and not b_even(w))
    check(d ^ other, lambda w: a_multiple_of_3(w) != b_even(w))
    check(~d, lambda w: not a_multiple_of_3(w))


def test_library_methods_that_call_the_replaced_ones_still_work(d):
    other = even_b_dfa()
    assert (d & d) == d
    assert (d | d) == d
    assert (~d).accepts_input("a")
    assert d == d.minimize(keep_original_names=True)
    assert (d <= d, d < d, d >= d, d > d) == (True, False, True, False)
    assert d.issubset(d) and d.issuperset(d)
    assert d.isdisjoint(d.complement())
    assert not d.isdisjoint(other)
    assert (d ^ d).isempty()
    assert (d - d).isempty()
    assert d.symmetric_difference(d).isempty()
    assert d.difference(d).isempty()


@pytest.mark.parametrize("name", ["union", "intersection", "difference"])
def test_dfa_signatures_match_the_library(name):
    ours = inspect.signature(getattr(ExtendedDFA, name))
    theirs = inspect.signature(getattr(DFA, name))
    assert list(ours.parameters) == list(theirs.parameters)
    assert [p.kind for p in ours.parameters.values()] == [
        p.kind for p in theirs.parameters.values()
    ]


@pytest.mark.parametrize("name", ["union", "kleene_star", "reverse"])
def test_nfa_signatures_match_the_library(name):
    ours = inspect.signature(getattr(ExtendedNFA, name))
    theirs = inspect.signature(getattr(NFA, name))
    assert list(ours.parameters) == list(theirs.parameters)
    assert [p.kind for p in ours.parameters.values()] == [
        p.kind for p in theirs.parameters.values()
    ]


# ----------------------------------------------- NFA operations (42, 45, 46)
def test_union_of_two_nfas():
    first, second = ends_with_ab_nfa(), chain_epsilon_nfa()
    result = first.union(second)
    assert type(result) is ExtendedNFA
    assert result.input_symbols == {"a", "b"}
    assert result.initial_state == "init"
    assert (1, "0") in result.states and (2, "p") in result.states
    check(result, lambda w: w.endswith("ab") or "b" not in w)
    check(second.union(first), lambda w: w.endswith("ab") or "b" not in w)


def test_union_of_an_nfa_and_a_dfa(n, d):
    check(n.union(d), lambda w: n_language(w) or a_multiple_of_3(w))


def test_union_operator_between_two_nfas(n):
    other = ends_with_ab_nfa()
    check(n | other, lambda w: n_language(w) or w.endswith("ab"))


def test_concatenation_of_two_nfas():
    first, second = ends_with_ab_nfa(), chain_epsilon_nfa()
    result = first.concatenation(second)
    assert type(result) is ExtendedNFA
    assert result.initial_state == (1, "0")
    assert result.final_states == {(2, "r")}

    def expected(word):
        return any(
            word[:cut].endswith("ab") and "b" not in word[cut:]
            for cut in range(len(word) + 1)
        )

    check(result, expected)


def test_concatenation_of_two_dfas(d):
    result = d.concatenation(even_b_dfa())
    assert type(result) is ExtendedNFA

    def expected(word):
        return any(
            a_multiple_of_3(word[:cut]) and b_even(word[cut:])
            for cut in range(len(word) + 1)
        )

    check(result, expected)


def test_kleene_star_of_an_nfa():
    star = ends_with_ab_nfa().kleene_star()
    assert type(star) is ExtendedNFA
    assert star.initial_state == "init"
    assert star.final_states == {"init"}
    check(star, lambda w: w == "" or w.endswith("ab"))


def test_kleene_star_of_a_dfa(d):
    star = d.kleene_star()
    assert type(star) is ExtendedNFA
    assert star.accepts_input("")
    check(star, a_multiple_of_3)
    check(chain_epsilon_nfa().kleene_star(), lambda w: "b" not in w, "a")


def test_kleene_star_chooses_a_fresh_initial_name():
    automaton = ExtendedDFA(
        states={"init"},
        input_symbols={"a"},
        transitions={"init": {"a": "init"}},
        initial_state="init",
        final_states=set(),
    )
    star = automaton.kleene_star()
    assert star.initial_state == "init'"
    assert star.accepts_input("")
    assert not star.accepts_input("a")


def test_documentation_example_of_the_rational_operations(d):
    union = d.union(d)
    concatenation = d.concatenation(d)
    star = d.kleene_star()
    assert (
        union.accepts_input("a"),
        concatenation.accepts_input("aaaaaa"),
        star.accepts_input(""),
    ) == (False, True, True)


def test_rational_operations_do_not_modify_their_operands(n):
    states = n.states
    other = ends_with_ab_nfa()
    n.union(other)
    n.concatenation(other)
    n.kleene_star()
    assert n.states == states
    assert other.states == {"0", "1", "2"}


# ------------------------------------------------------ library names
LOT4_NAMES = [
    "concatenation",
    "left_quotient_word",
    "right_quotient_word",
    "brzozowski_minimize",
]


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot4_names_are_not_defined_by_the_library(cls):
    assert [name for name in LOT4_NAMES if hasattr(cls, name)] == []
