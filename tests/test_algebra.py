"""Lot 7: Nerode classes, residual automaton, morphisms, monoids."""

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.algebra import NerodeClass, TransformationMonoid
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
    empty_language_ab,
    even_a_four_states,
    even_b_dfa,
    three_a_partial,
    two_state_cycle,
    unreachable_state_dfa,
)
from nfa_samples import (
    all_words,
    ends_with_ab_dfa,
    same_language,
    universal_dfa,
)

DFA_SAMPLES = [
    a_star_partial,
    ab_astar_dfa,
    empty_language_ab,
    even_a_four_states,
    even_b_dfa,
    three_a_partial,
    two_state_cycle,
    unreachable_state_dfa,
    ends_with_ab_dfa,
    universal_dfa,
]


# --------------------------------------------- Myhill-Nerode classes (59)
def test_classes_of_the_documentation_fixture(d):
    assert d.myhill_nerode_classes() == [
        NerodeClass("", frozenset({"0"}), True),
        NerodeClass("a", frozenset({"1"}), False),
        NerodeClass("aa", frozenset({"2"}), False),
    ]


def test_classes_merge_equivalent_states():
    assert even_a_four_states().myhill_nerode_classes() == [
        NerodeClass("", frozenset({"0", "2"}), True),
        NerodeClass("a", frozenset({"1", "3"}), False),
    ]


def test_classes_of_a_partial_automaton_with_a_dead_state():
    classes = ab_astar_dfa().myhill_nerode_classes()
    assert [item.word for item in classes] == ["", "a", "b", "ab"]
    assert [item.states for item in classes] == [
        frozenset({"q0"}),
        frozenset({"q1"}),
        frozenset({"q4", "sink"}),
        frozenset({"q2"}),
    ]
    assert [item.accepting for item in classes] == [
        False,
        False,
        False,
        True,
    ]


@pytest.mark.parametrize("make", DFA_SAMPLES, ids=lambda f: f.__name__)
def test_there_is_one_class_per_state_of_the_minimal_automaton(make):
    automaton = make()
    classes = automaton.myhill_nerode_classes()
    assert len(classes) == len(automaton.minimize().states)
    completed = automaton.complete()
    accessible = completed.accessible_states()
    union = frozenset().union(*(item.states for item in classes))
    assert union == accessible
    assert sum(len(item.states) for item in classes) == len(accessible)


@pytest.mark.parametrize("make", DFA_SAMPLES, ids=lambda f: f.__name__)
def test_the_word_of_a_class_leads_to_the_class(make):
    automaton = make()
    completed = automaton.complete()
    for item in automaton.myhill_nerode_classes():
        trace = completed.execution_trace(item.word)
        reached = trace[-1][2] if trace else completed.initial_state
        assert reached in item.states
        assert completed.accepts_input(item.word) == item.accepting


def test_classes_are_ordered_by_their_word(d):
    words = [item.word for item in ends_with_ab_dfa().myhill_nerode_classes()]
    assert words == sorted(words, key=lambda word: (len(word), word))
    assert [item.word for item in d.myhill_nerode_classes()] == ["", "a", "aa"]


# ----------------------------------------------- residual automaton (60)
def test_residual_automaton_documentation_example(d):
    residual = d.residual_automaton()
    assert type(residual) is ExtendedDFA
    assert sorted(map(str, residual.states)) == ["q0", "q1", "q2"]
    assert residual.initial_state == "q0"
    assert residual.final_states == {"q0"}
    assert dict(residual.transitions["q0"]) == {"a": "q1", "b": "q0"}
    assert dict(residual.transitions["q1"]) == {"a": "q2", "b": "q1"}
    assert dict(residual.transitions["q2"]) == {"a": "q0", "b": "q2"}


def test_residual_automaton_of_a_partial_automaton():
    original = ab_astar_dfa()
    residual = original.residual_automaton()
    assert residual.states == {"q0", "q1", "q2", "q3"}
    assert residual.final_states == {"q3"}
    assert dict(residual.transitions["q0"]) == {"a": "q1", "b": "q2"}
    assert dict(residual.transitions["q1"]) == {"a": "q2", "b": "q3"}
    assert dict(residual.transitions["q2"]) == {"a": "q2", "b": "q2"}
    assert dict(residual.transitions["q3"]) == {"a": "q3", "b": "q2"}
    assert same_language(residual, original, "ab")


@pytest.mark.parametrize("make", DFA_SAMPLES, ids=lambda f: f.__name__)
def test_residual_automaton_is_the_minimal_complete_dfa(make):
    automaton = make()
    residual = automaton.residual_automaton()
    assert residual.is_complete()
    assert residual.is_minimal()
    assert residual.is_isomorphic_to(automaton.minimize())
    assert same_language(residual, automaton, sorted(automaton.input_symbols))
    assert len(residual.states) == len(automaton.myhill_nerode_classes())


@pytest.mark.parametrize("make", DFA_SAMPLES, ids=lambda f: f.__name__)
def test_the_states_of_the_residual_automaton_are_the_quotients(make):
    automaton = make()
    residual = automaton.residual_automaton()
    alphabet = sorted(automaton.input_symbols)
    for item in automaton.myhill_nerode_classes():
        quotient = automaton.left_quotient_word(item.word)
        state = residual.left_quotient_word(item.word)
        assert same_language(quotient, state, alphabet, 4)


def test_residual_automaton_does_not_modify_the_original(d):
    states = d.states
    d.residual_automaton()
    d.myhill_nerode_classes()
    assert d.states == states


# ------------------------------------------------------ morphisms (61)
def test_is_morphism_to_documentation_example(d):
    assert d.is_morphism_to(d, {"0": "0", "1": "1", "2": "2"}) is True


def test_a_minimisation_is_a_strict_morphism():
    original = even_a_four_states()
    reduced = original.minimize(keep_original_names=True)
    mapping = {"0": "0", "1": "1", "2": "0", "3": "1"}
    assert original.is_morphism_to(reduced, mapping)
    assert original.is_morphism_to(reduced, mapping, strict=True)


def test_morphism_requires_a_total_map_with_images_in_the_target(d):
    assert not d.is_morphism_to(d, {"0": "0", "1": "1"})
    assert not d.is_morphism_to(d, {"0": "0", "1": "1", "2": "9"})
    assert not d.is_morphism_to(
        d, {"0": "0", "1": "1", "2": "2", "3": "0"}
    )


def test_morphism_must_preserve_the_initial_state_and_the_transitions(d):
    assert not d.is_morphism_to(d, {"0": "1", "1": "2", "2": "0"})
    assert not d.is_morphism_to(d, {"0": "0", "1": "0", "2": "0"})


def test_morphism_must_send_final_states_to_final_states(d):
    reduced = even_a_four_states().minimize(keep_original_names=True)
    swapped = {"0": "0", "1": "1", "2": "1", "3": "1"}
    assert not even_a_four_states().is_morphism_to(reduced, swapped)


def test_identity_is_a_morphism_for_an_nfa(n):
    identity = {"p": "p", "q": "q", "r": "r"}
    assert n.is_morphism_to(n, identity)
    assert n.is_morphism_to(n, identity, strict=True)
    assert not n.is_morphism_to(n, {"p": "p", "q": "r", "r": "q"})


def test_morphism_accepts_a_plain_library_automaton(d, pure_d):
    assert d.is_morphism_to(pure_d, {"0": "0", "1": "1", "2": "2"})


def test_quotient_by_documentation_example(d):
    merged = d.quotient_by({"0": "0", "1": "0", "2": "2"})
    assert type(merged) is ExtendedNFA
    assert sorted(merged.states) == ["0", "2"]
    assert merged.initial_state == "0"
    assert merged.final_states == {"0"}
    assert dict(merged.transitions["0"]) == {
        "a": frozenset({"0", "2"}),
        "b": frozenset({"0"}),
    }
    assert dict(merged.transitions["2"]) == {
        "a": frozenset({"0"}),
        "b": frozenset({"2"}),
    }


def test_the_merging_map_is_a_morphism_and_may_add_words(d):
    mapping = {"0": "0", "1": "0", "2": "2"}
    merged = d.quotient_by(mapping)
    assert d.is_morphism_to(merged, mapping)
    assert not d.is_morphism_to(merged, mapping, strict=True)
    for word in all_words("ab", 5):
        if d.accepts_input(word):
            assert merged.accepts_input(word)
    assert merged.accepts_input("a") and not d.accepts_input("a")


def test_quotient_by_a_congruence_keeps_the_language():
    original = even_a_four_states()
    mapping = {"0": "e", "1": "o", "2": "e", "3": "o"}
    merged = original.quotient_by(mapping)
    assert sorted(merged.states) == ["e", "o"]
    assert original.is_morphism_to(merged, mapping, strict=True)
    assert same_language(merged, original, "a")


def test_quotient_by_needs_a_map_on_every_state(d):
    with pytest.raises(ValueError):
        d.quotient_by({"0": "0", "1": "0"})
    with pytest.raises(ValueError):
        d.quotient_by({"0": "0", "1": "0", "2": "2", "3": "3"})


def test_project_documentation_example(d):
    projected = d.project({"a": "x", "b": None})
    assert type(projected) is ExtendedNFA
    assert projected.accepts_input("xxx") is True
    assert projected.input_symbols == {"x"}
    for word in all_words("x", 8):
        assert projected.accepts_input(word) == (len(word) % 3 == 0)


def test_project_relabels_symbols(d):
    projected = d.project({"a": "x", "b": "y"})
    assert projected.input_symbols == {"x", "y"}
    for word in all_words("ab", 5):
        translated = word.translate(str.maketrans("ab", "xy"))
        assert projected.accepts_input(translated) == d.accepts_input(word)


def test_project_merges_symbols(d):
    projected = d.project({"a": "x", "b": "x"})
    assert projected.input_symbols == {"x"}
    assert all(projected.accepts_input(w) for w in all_words("x", 5))


def test_project_keeps_the_symbols_that_are_not_mapped(d):
    projected = d.project({"a": "x"})
    assert projected.input_symbols == {"x", "b"}
    for word in all_words("ab", 5):
        translated = word.translate(str.maketrans("a", "x"))
        assert projected.accepts_input(translated) == d.accepts_input(word)


def test_project_erases_symbols_of_an_nfa_with_epsilon_transitions(n):
    projected = n.project({"a": None})
    assert projected.input_symbols == {"b"}
    assert all(projected.accepts_input(w) for w in all_words("b", 5))


def test_morphism_operations_do_not_modify_the_automaton(d):
    states, transitions = d.states, d.transitions
    d.quotient_by({"0": "0", "1": "0", "2": "2"})
    d.project({"a": "x", "b": None})
    assert d.states == states
    assert d.transitions == transitions


# ------------------------------------------------- syntactic monoid (62)
def element_of(automaton, monoid, word):
    minimal = automaton.minimize(keep_original_names=True)
    result = []
    for state in monoid.states:
        current = state
        for symbol in word:
            current = minimal.transitions[current][symbol]
        result.append(monoid.states.index(current))
    return tuple(result)


def test_syntactic_monoid_documentation_example(d):
    monoid = d.syntactic_monoid()
    assert isinstance(monoid, TransformationMonoid)
    assert len(monoid) == 3
    assert monoid.states == ("0", "1", "2")
    assert monoid.elements == ((0, 1, 2), (1, 2, 0), (2, 0, 1))
    assert monoid.words == ((), ("a",), ("a", "a"))
    assert monoid.identity == (0, 1, 2)
    assert monoid.word_of((2, 0, 1)) == "aa"
    assert monoid.product((1, 2, 0), (1, 2, 0)) == (2, 0, 1)
    assert monoid.mapping((1, 2, 0)) == {"0": "1", "1": "2", "2": "0"}
    assert monoid.is_commutative()
    assert monoid.idempotents() == [(0, 1, 2)]
    assert (1, 2, 0) in monoid
    assert (0, 0, 0) not in monoid
    assert list(monoid) == list(monoid.elements)


def test_syntactic_and_transition_monoids_differ_for_a_non_minimal_automaton():
    automaton = even_a_four_states()
    transition = automaton.transition_monoid()
    assert len(transition) == 4
    assert [transition.word_of(e) for e in transition] == [
        "",
        "a",
        "aa",
        "aaa",
    ]
    assert transition.elements[1] == (1, 2, 3, 0)
    syntactic = automaton.syntactic_monoid()
    assert len(syntactic) == 2
    assert syntactic.states == ("0", "1")
    assert syntactic.elements == ((0, 1), (1, 0))
    assert syntactic.words == ((), ("a",))


def test_syntactic_monoid_of_ends_with_ab():
    monoid = ends_with_ab_dfa().syntactic_monoid()
    assert monoid.states == ("s0", "s1", "s2")
    assert len(monoid) == 5
    assert [monoid.word_of(e) for e in monoid] == ["", "a", "b", "ab", "bb"]
    assert monoid.elements[3] == (2, 2, 2)
    assert not monoid.is_commutative()
    assert monoid.idempotents() == [
        (0, 1, 2),
        (1, 1, 1),
        (2, 2, 2),
        (0, 0, 0),
    ]


def test_syntactic_monoid_of_small_languages():
    star = a_star_partial().syntactic_monoid()
    assert star.states == ("0", "sink")
    assert star.elements == ((0, 1), (1, 1))
    assert star.words == ((), ("b",))
    assert len(universal_dfa().syntactic_monoid()) == 1
    assert len(empty_language_ab().syntactic_monoid()) == 1


@pytest.mark.parametrize(
    "make", [ends_with_ab_dfa, even_b_dfa], ids=lambda f: f.__name__
)
def test_the_product_is_the_element_of_the_concatenation(make):
    automaton = make()
    monoid = automaton.syntactic_monoid()
    alphabet = "ab"
    for first in all_words(alphabet, 3):
        for second in all_words(alphabet, 3):
            left = element_of(automaton, monoid, first)
            right = element_of(automaton, monoid, second)
            joined = element_of(automaton, monoid, first + second)
            assert left in monoid
            assert monoid.product(left, right) == joined


def test_the_monoid_is_closed_and_associative():
    monoid = ends_with_ab_dfa().syntactic_monoid()
    for x in monoid:
        for y in monoid:
            assert monoid.product(x, y) in monoid
            for z in monoid:
                assert monoid.product(monoid.product(x, y), z) == (
                    monoid.product(x, monoid.product(y, z))
                )
        assert monoid.product(monoid.identity, x) == x
        assert monoid.product(x, monoid.identity) == x


def test_monoid_errors_and_immutability(d):
    monoid = d.syntactic_monoid()
    with pytest.raises(ValueError):
        monoid.word_of((0, 0, 0))
    with pytest.raises(ValueError):
        monoid.product((0, 0, 0), (0, 1, 2))
    with pytest.raises(ValueError):
        monoid.mapping((0, 0, 0))
    with pytest.raises(AttributeError):
        monoid.states = ()
    assert "3 elements" in repr(monoid)


def test_monoid_operations_do_not_modify_the_automaton(d):
    states = d.states
    d.syntactic_monoid()
    d.transition_monoid()
    assert d.states == states


# ------------------------------------------------------ library names
LOT7_NAMES = [
    "equation_system",
    "myhill_nerode_classes",
    "residual_automaton",
    "is_morphism_to",
    "project",
    "quotient_by",
    "syntactic_monoid",
    "transition_monoid",
]


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot7_names_are_not_defined_by_the_library(cls):
    assert [name for name in LOT7_NAMES if hasattr(cls, name)] == []
