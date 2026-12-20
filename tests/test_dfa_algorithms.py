"""Lot 2: word, trace, completeness, complement, product, prefix, minimal."""

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
    empty_language_ab,
    even_a_four_states,
    even_b_dfa,
    prefix_chain,
    prefix_closed_complete,
    prefix_closed_short,
    prefix_not_closed,
    three_a_partial,
    two_state_cycle,
    unreachable_state_dfa,
)

WORDS = [
    "", "a", "b", "aa", "ab", "ba", "bb", "aaa", "aab", "aba", "abb",
    "baa", "abaa", "abaaa", "aaab", "abaaaa",
]


def same_language_on_words(first, second, words=WORDS):
    kept_first = [word for word in words if first.accepts_input(word)]
    kept_second = [word for word in words if second.accepts_input(word)]
    return kept_first == kept_second


# ------------------------------------------------------------ word (15)
def test_accepts_is_an_alias_of_accepts_input(d, n):
    assert d.accepts("aaa") is True
    assert d.accepts("aa") is False
    assert d.accepts("") is True
    assert n.accepts("ab") is True
    assert n.accepts("b") is False


# ------------------------------------------------------- trace (16, DFA)
def test_execution_trace_on_the_documentation_fixture(d):
    assert d.execution_trace("aab") == [
        ("0", "a", "1"),
        ("1", "a", "2"),
        ("2", "b", "2"),
    ]
    assert d.execution_trace("") == []


def test_execution_trace_stops_where_no_transition_exists():
    assert a_star_partial().execution_trace("aab") == [
        ("0", "a", "0"),
        ("0", "a", "0"),
    ]


def test_execution_trace_rejects_symbols_outside_the_alphabet(d):
    with pytest.raises(ValueError):
        d.execution_trace("abc")


# ------------------------------------------------ completeness (20, 21)
def test_is_complete(d):
    assert d.is_complete()
    assert not a_star_partial().is_complete()
    assert not ab_astar_dfa().is_complete()


def test_complete_adds_a_sink_state():
    original = a_star_partial()
    completed = original.complete()
    assert completed is not original
    assert completed.states == {"0", "sink"}
    assert completed.is_complete()
    assert dict(completed.transitions["sink"]) == {"a": "sink", "b": "sink"}
    assert dict(completed.transitions["0"]) == {"a": "0", "b": "sink"}
    assert completed.final_states == {"0"}
    assert completed.accepts_input("aaa")
    assert not completed.accepts_input("ab")
    assert not completed.accepts_input("ba")
    assert not original.is_complete()
    assert original.states == {"0"}


def test_complete_of_a_complete_automaton_returns_a_new_object(d):
    completed = d.complete()
    assert completed is not d
    assert completed.states == d.states
    assert completed.is_complete()


def test_complete_chooses_a_fresh_sink_name():
    automaton = ExtendedDFA(
        states={"sink"},
        input_symbols={"a", "b"},
        transitions={"sink": {"a": "sink"}},
        initial_state="sink",
        final_states={"sink"},
        allow_partial=True,
    )
    completed = automaton.complete()
    assert completed.states == {"sink", "sink'"}
    assert completed.is_complete()
    assert a_star_partial().complete(sink="dead").states == {"0", "dead"}


# ------------------------------------------------------- complement (22)
def test_complement_on_the_documentation_fixture(d):
    plain = d.complement()
    minimal = d.complement(minify=True, retain_names=True)
    assert plain.accepts_input("a")
    assert plain.accepts_input("aa")
    assert not plain.accepts_input("aaa")
    assert not plain.accepts_input("")
    assert sorted(minimal.states) == ["0", "1", "2"]
    assert minimal.accepts_input("a")
    assert not minimal.accepts_input("aaa")


def test_complement_completes_a_partial_automaton_first():
    original = a_star_partial()
    result = original.complement()
    assert result.is_complete()
    for word in ("b", "ab", "ba", "aab"):
        assert result.accepts_input(word)
    for word in ("", "a", "aaa"):
        assert not result.accepts_input(word)
    assert not original.is_complete()


def test_complement_with_minify():
    named = a_star_partial().complement(minify=True, retain_names=True)
    assert sorted(named.states) == ["0", "sink"]
    anonymous = a_star_partial().complement(minify=True)
    assert all(isinstance(state, frozenset) for state in anonymous.states)


def test_complement_twice_gives_the_same_language(d):
    assert same_language_on_words(d.complement().complement(), d)


# --------------------------------------------------------- product (23)
def test_product_documentation_example(d):
    product = d.product(d, is_final=lambda s1, s2: s1 == s2)
    assert sorted(product.states) == [("0", "0"), ("1", "1"), ("2", "2")]


def test_product_is_the_intersection_by_default(d):
    product = d.product(even_b_dfa())
    assert len(product.states) == 6
    for word in ("", "aaa", "bb", "aaabb", "abbaa"):
        assert product.accepts_input(word)
    for word in ("b", "aaab", "ab", "a"):
        assert not product.accepts_input(word)


def test_product_with_a_custom_final_predicate(d):
    union = d.product(
        even_b_dfa(), is_final=lambda s1, s2: s1 == "0" or s2 == "e"
    )
    for word in ("", "a", "b", "aaab", "abb"):
        assert union.accepts_input(word)
    for word in ("ab", "abbb", "aab"):
        assert not union.accepts_input(word)


def test_product_of_a_partial_automaton_is_partial(d):
    product = a_star_partial().product(d)
    assert len(product.states) == 3
    assert product.accepts_input("")
    assert product.accepts_input("aaa")
    assert product.accepts_input("aaaaaa")
    assert not product.accepts_input("a")
    assert not product.accepts_input("aaaa")
    assert not product.accepts_input("b")


def test_product_refuses_different_alphabets(d):
    with pytest.raises(ValueError):
        d.product(even_a_four_states())


def test_product_does_not_modify_its_operands(d):
    other = even_b_dfa()
    states_d, states_other = d.states, other.states
    d.product(other)
    assert d.states == states_d
    assert other.states == states_other


# ----------------------------------------------------------- prefix (27, 28)
def test_is_prefix_closed():
    assert prefix_closed_short().is_prefix_closed()
    assert prefix_closed_complete().is_prefix_closed()
    assert empty_language_ab().is_prefix_closed()
    assert not prefix_not_closed().is_prefix_closed()
    assert not prefix_chain().is_prefix_closed()


def test_is_prefix_closed_on_the_documentation_fixture(d):
    assert d.is_prefix_closed() is False
    assert d.prefix_closed_sublanguage().accepts_input("")


def test_prefix_closed_sublanguage_of_d(d):
    sub = d.prefix_closed_sublanguage()
    assert sub.states == {"0"}
    for word in ("", "b", "bbb"):
        assert sub.accepts_input(word)
    for word in ("a", "ab", "aaa"):
        assert not sub.accepts_input(word)
    assert sub.is_prefix_closed()


def test_prefix_closed_sublanguage_drops_words_with_a_rejected_prefix():
    sub = prefix_chain().prefix_closed_sublanguage()
    assert sub.states == {"0", "1"}
    for word in ("", "a", "ab", "aba", "abab"):
        assert sub.accepts_input(word)
    for word in ("aa", "aaa", "b", "abb"):
        assert not sub.accepts_input(word)
    assert sub.is_prefix_closed()


def test_prefix_closed_sublanguage_when_the_empty_word_is_rejected():
    sub = prefix_not_closed().prefix_closed_sublanguage()
    assert sub.states == {"0"}
    assert not sub.accepts_input("")
    assert not sub.accepts_input("a")


def test_prefix_closed_sublanguage_of_a_complete_automaton():
    sub = prefix_closed_complete().prefix_closed_sublanguage()
    assert sub.states == {"0", "1"}
    assert sub.accepts_input("")
    assert sub.accepts_input("a")
    assert not sub.accepts_input("aa")
    assert not sub.accepts_input("b")


# ------------------------------------------------ minimisation (29 to 32)
def test_distinguishable_states_on_the_documentation_fixture(d):
    assert d.distinguishable_states() == {
        frozenset({"1", "2"}),
        frozenset({"1", "0"}),
        frozenset({"0", "2"}),
    }


def test_pair_table_records_the_marking_round(d):
    assert d.pair_table() == {
        frozenset({"0", "1"}): 0,
        frozenset({"0", "2"}): 0,
        frozenset({"1", "2"}): 1,
    }


def test_pair_table_str_on_the_documentation_fixture(d):
    assert d.pair_table_str(show_round=True) == " 0 1\n1 0\n2 0 1"
    assert d.pair_table_str() == " 0 1\n1 X\n2 X X"


def test_print_pair_table(d, capsys):
    d.print_pair_table(show_round=True)
    assert capsys.readouterr().out == " 0 1\n1 0\n2 0 1\n"


def test_pair_table_with_equivalent_states():
    automaton = even_a_four_states()
    assert automaton.pair_table_str(show_round=True) == (
        " 0 1 2\n1 0\n2 - 0\n3 0 - 0"
    )
    assert automaton.distinguishable_states() == {
        frozenset({"0", "1"}),
        frozenset({"0", "3"}),
        frozenset({"1", "2"}),
        frozenset({"2", "3"}),
    }


def test_equivalence_classes(d):
    assert d.equivalence_classes() == [
        frozenset({"0"}),
        frozenset({"1"}),
        frozenset({"2"}),
    ]
    assert even_a_four_states().equivalence_classes() == [
        frozenset({"0", "2"}),
        frozenset({"1", "3"}),
    ]


def test_is_minimal(d):
    assert d.is_minimal()
    assert not even_a_four_states().is_minimal()
    assert not unreachable_state_dfa().is_minimal()
    assert not ab_astar_dfa().is_minimal()
    assert a_star_partial().is_minimal()
    assert two_state_cycle().is_minimal()


def test_minimize_on_the_documentation_fixture(d):
    assert sorted(map(str, d.minimize().states)) == [
        "frozenset({'0'})",
        "frozenset({'1'})",
        "frozenset({'2'})",
    ]
    assert sorted(d.minimize(keep_original_names=True).states) == [
        "0",
        "1",
        "2",
    ]


def test_minimize_merges_equivalent_states():
    original = even_a_four_states()
    reduced = original.minimize(keep_original_names=True)
    assert reduced.states == {"0", "1"}
    assert reduced.final_states == {"0"}
    assert dict(reduced.transitions["0"]) == {"a": "1"}
    assert dict(reduced.transitions["1"]) == {"a": "0"}
    for count in range(8):
        assert reduced.accepts_input("a" * count) == (count % 2 == 0)
    assert reduced.is_minimal()
    assert not original.is_minimal()
    assert len(original.states) == 4


def test_minimize_removes_unreachable_states():
    reduced = unreachable_state_dfa().minimize(keep_original_names=True)
    assert reduced.states == {"0", "1"}
    assert reduced.minimize().is_minimal()


def test_minimize_completes_a_partial_automaton():
    reduced = a_star_partial().minimize(keep_original_names=True)
    assert reduced.is_complete()
    assert reduced.states == {"0", "sink"}
    assert reduced.accepts_input("aaa")
    assert not reduced.accepts_input("b")


def test_minimize_merges_the_dead_state_with_the_sink():
    original = ab_astar_dfa()
    reduced = original.minimize(keep_original_names=True)
    assert reduced.states == {"q0", "q1", "q2", "q4"}
    assert reduced.is_complete()
    assert same_language_on_words(reduced, original)
    for word in ("ab", "abaa"):
        assert reduced.accepts_input(word)
    for word in ("a", "b", "abb", "aab"):
        assert not reduced.accepts_input(word)
    assert len(original.minimize().states) == 4


def test_minimize_does_not_modify_the_original(d):
    states = d.states
    d.minimize()
    assert d.states == states


def test_minimize_is_composable_with_trim_and_complement(d):
    assert same_language_on_words(d.trim().minimize(), d)
    assert same_language_on_words(d.complement().minimize(), d.complement())


# ------------------------------------------------------ library names
LOT2_NAMES = [
    "accepts",
    "execution_trace",
    "is_complete",
    "complete",
    "product",
    "is_included_in",
    "is_equivalent",
    "is_isomorphic_to",
    "is_prefix_closed",
    "prefix_closed_sublanguage",
    "distinguishable_states",
    "pair_table",
    "pair_table_str",
    "print_pair_table",
    "equivalence_classes",
    "is_minimal",
    "minimize",
]


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot2_names_are_not_defined_by_the_library(cls):
    assert [name for name in LOT2_NAMES if hasattr(cls, name)] == []
