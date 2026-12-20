"""Lot 1: traversals, accessibility, trim, SCC, cycles, emptiness."""

import pytest
from automata.fa.dfa import DFA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

from automata_extensions.fa import ExtendedDFA, ExtendedGNFA, ExtendedNFA
from automata_extensions.utils.ordering import sorted_states


# ------------------------------------------------------- test automata
def partial_dfa():
    """q3 unreachable, q4 dead end. Language: a b a*."""
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q4", "b": "q2"},
            "q2": {"a": "q2"},
            "q3": {"a": "q0"},
            "q4": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def tree_dfa():
    """Acyclic. Language: {aa, ba}."""
    return ExtendedDFA(
        states={"0", "1", "2", "3", "4"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "2"},
            "1": {"a": "3"},
            "2": {"a": "4"},
            "3": {},
            "4": {},
        },
        initial_state="0",
        final_states={"3", "4"},
        allow_partial=True,
    )


def empty_language_dfa():
    """One state, no final state, one loop. Language: empty."""
    return ExtendedDFA(
        states={"s"},
        input_symbols={"a"},
        transitions={"s": {"a": "s"}},
        initial_state="s",
        final_states=set(),
    )


def one_state_loop_dfa():
    """One accepting state with a loop. Language: a*."""
    return ExtendedDFA(
        states={"s"},
        input_symbols={"a"},
        transitions={"s": {"a": "s"}},
        initial_state="s",
        final_states={"s"},
    )


def two_cycles_dfa():
    """Two components {1,2} and {3,4}. Infinite language."""
    return ExtendedDFA(
        states={"1", "2", "3", "4"},
        input_symbols={"a", "b"},
        transitions={
            "1": {"a": "2"},
            "2": {"a": "1", "b": "3"},
            "3": {"a": "4"},
            "4": {"a": "3"},
        },
        initial_state="1",
        final_states={"4"},
        allow_partial=True,
    )


def dead_loop_dfa():
    """Loops on a dead state t and on an unreachable state u. Language {a}."""
    return ExtendedDFA(
        states={"s", "f", "t", "u"},
        input_symbols={"a", "b"},
        transitions={
            "s": {"a": "f", "b": "t"},
            "f": {},
            "t": {"a": "t", "b": "t"},
            "u": {"a": "u"},
        },
        initial_state="s",
        final_states={"f"},
        allow_partial=True,
    )


def unreachable_final_dfa():
    """The only final state is unreachable. Language: empty."""
    return ExtendedDFA(
        states={"s", "f"},
        input_symbols={"a"},
        transitions={"s": {"a": "s"}, "f": {"a": "f"}},
        initial_state="s",
        final_states={"f"},
    )


def dead_nfa():
    """z unreachable, x and y dead. Language: a+."""
    return ExtendedNFA(
        states={"p", "q", "x", "y", "z"},
        input_symbols={"a"},
        transitions={
            "p": {"a": {"q", "x"}},
            "q": {"a": {"q"}},
            "x": {"a": {"y"}},
            "y": {},
            "z": {"a": {"q"}},
        },
        initial_state="p",
        final_states={"q"},
    )


def epsilon_cycle_nfa():
    """Only an epsilon-cycle. Language: {empty word}."""
    return ExtendedNFA(
        states={"s", "t"},
        input_symbols={"a"},
        transitions={"s": {"": {"t"}}, "t": {"": {"s"}}},
        initial_state="s",
        final_states={"t"},
    )


ALL_FACTORIES = [
    partial_dfa,
    tree_dfa,
    empty_language_dfa,
    one_state_loop_dfa,
    two_cycles_dfa,
    dead_loop_dfa,
    unreachable_final_dfa,
    dead_nfa,
    epsilon_cycle_nfa,
]
NON_EMPTY_LANGUAGE = [
    partial_dfa,
    tree_dfa,
    one_state_loop_dfa,
    two_cycles_dfa,
    dead_loop_dfa,
    dead_nfa,
    epsilon_cycle_nfa,
]


# ----------------------------------------- documentation v1 (fixture d)
def test_documentation_examples_on_d(d):
    assert sorted(d.accessible_states()) == ["0", "1", "2"]
    assert d.is_accessible("2")
    assert sorted(d.coaccessible_states()) == ["0", "1", "2"]
    assert d.is_coaccessible("0")
    assert sorted(d.useful_states()) == ["0", "1", "2"]
    assert d.is_trim()
    assert d.trim().states == d.useful_states()
    assert sorted(d.reachable_states("1")) == ["0", "1", "2"]
    assert d.predecessors_graph("1") == {"1", "0"}
    assert d.successors_graph("1") == {"1", "2"}
    assert d.bfs() == ["0", "1", "2"]
    assert d.dfs() == ["0", "1", "2"]
    assert d.has_cycle() is True
    assert d.has_cycle_from("0") is True
    assert d.is_empty() is False
    assert d.is_finite() is False
    assert d.strongly_connected_components() == [frozenset({"0", "1", "2"})]
    assert d.is_strongly_connected()


def test_results_are_frozensets(d):
    assert isinstance(d.accessible_states(), frozenset)
    assert isinstance(d.coaccessible_states(), frozenset)
    assert isinstance(d.useful_states(), frozenset)
    assert isinstance(d.successors_graph("0"), frozenset)


# --------------------------------------------------- traversals (1, 2)
def test_bfs_visits_by_levels_and_dfs_by_depth():
    tree = tree_dfa()
    assert tree.bfs() == ["0", "1", "2", "3", "4"]
    assert tree.dfs() == ["0", "1", "3", "2", "4"]
    assert tree.dfs(recursive=True) == ["0", "1", "3", "2", "4"]


def test_traversals_from_a_given_state():
    tree = tree_dfa()
    assert tree.bfs("2") == ["2", "4"]
    assert tree.dfs("1") == ["1", "3"]


def test_traversals_skip_unreachable_states():
    dfa = partial_dfa()
    assert dfa.bfs() == ["q0", "q1", "q2", "q4"]
    assert dfa.dfs() == ["q0", "q1", "q2", "q4"]
    assert dfa.bfs("q3") == ["q3", "q0", "q1", "q2", "q4"]


def test_traversals_on_a_single_state():
    assert one_state_loop_dfa().bfs() == ["s"]
    assert one_state_loop_dfa().dfs() == ["s"]


@pytest.mark.parametrize("factory", ALL_FACTORIES, ids=lambda f: f.__name__)
def test_recursive_and_iterative_dfs_agree(factory):
    automaton = factory()
    assert automaton.dfs() == automaton.dfs(recursive=True)


# ------------------------------------- accessibility (3 to 7, 17, 18)
def test_accessibility_with_unreachable_and_dead_states():
    dfa = partial_dfa()
    assert dfa.accessible_states() == {"q0", "q1", "q2", "q4"}
    assert dfa.coaccessible_states() == {"q0", "q1", "q2", "q3"}
    assert dfa.useful_states() == {"q0", "q1", "q2"}
    assert dfa.is_accessible("q4") and not dfa.is_accessible("q3")
    assert dfa.is_coaccessible("q3") and not dfa.is_coaccessible("q4")
    assert not dfa.is_trim()


def test_reachable_states():
    dfa = partial_dfa()
    assert dfa.reachable_states("q4") == {"q4"}
    assert dfa.reachable_states("q3") == {"q0", "q1", "q2", "q3", "q4"}
    assert tree_dfa().reachable_states("1") == {"1", "3"}


def test_predecessors_and_successors_graph():
    tree = tree_dfa()
    assert tree.predecessors_graph("3") == {"1"}
    assert tree.predecessors_graph("0") == frozenset()
    assert tree.successors_graph("0") == {"1", "2"}
    assert tree.successors_graph("3") == frozenset()


def test_unreachable_final_state_gives_no_useful_state():
    dfa = unreachable_final_dfa()
    assert dfa.accessible_states() == {"s"}
    assert dfa.coaccessible_states() == {"f"}
    assert dfa.useful_states() == frozenset()


def test_unknown_state_raises_value_error(d):
    with pytest.raises(ValueError):
        d.reachable_states("zz")
    with pytest.raises(ValueError):
        d.is_accessible("zz")
    with pytest.raises(ValueError):
        d.is_coaccessible("zz")
    with pytest.raises(ValueError):
        d.bfs("zz")
    with pytest.raises(ValueError):
        d.dfs("zz")
    with pytest.raises(ValueError):
        d.has_cycle_from("zz")
    with pytest.raises(ValueError):
        d.successors_graph("zz")
    with pytest.raises(ValueError):
        d.predecessors_graph("zz")


# ----------------------------------------- trim and induced (8, 9, 19)
def test_trim_removes_unreachable_and_dead_states():
    original = partial_dfa()
    trimmed = original.trim()
    assert type(trimmed) is ExtendedDFA
    assert trimmed.states == {"q0", "q1", "q2"}
    assert trimmed.final_states == {"q2"}
    assert dict(trimmed.transitions["q1"]) == {"b": "q2"}
    for word in ("ab", "abaa", "abaaaa"):
        assert trimmed.accepts_input(word)
    for word in ("", "a", "b", "aa", "ba", "aba" + "b"):
        assert not trimmed.accepts_input(word)
    assert trimmed.is_trim()


def test_trim_does_not_modify_the_original():
    original = partial_dfa()
    states, transitions = original.states, original.transitions
    trimmed = original.trim()
    assert trimmed is not original
    assert original.states == states
    assert original.transitions == transitions
    assert not original.is_trim()


def test_trim_of_an_already_trim_automaton(d):
    trimmed = d.trim()
    assert trimmed is not d
    assert trimmed.states == d.states


def test_trim_on_an_nfa_removes_states_and_keeps_the_language():
    trimmed = dead_nfa().trim()
    assert type(trimmed) is ExtendedNFA
    assert trimmed.states == {"p", "q"}
    assert dict(trimmed.transitions["p"]) == {"a": frozenset({"q"})}
    assert trimmed.accepts_input("a")
    assert trimmed.accepts_input("aaa")
    assert not trimmed.accepts_input("")
    assert trimmed.is_trim()


def test_trim_keeps_epsilon_transitions(n):
    trimmed = n.trim()
    assert trimmed.states == n.states
    assert trimmed.accepts_input("")
    assert trimmed.accepts_input("ab")


def test_trim_of_the_empty_language_keeps_only_the_initial_state():
    trimmed = empty_language_dfa().trim()
    assert trimmed.states == {"s"}
    assert not trimmed.accepts_input("")
    assert not trimmed.accepts_input("a")
    assert not trimmed.is_trim()
    trimmed = unreachable_final_dfa().trim()
    assert trimmed.states == {"s"}
    assert trimmed.is_empty()


@pytest.mark.parametrize("factory", ALL_FACTORIES, ids=lambda f: f.__name__)
def test_trim_is_idempotent(factory):
    automaton = factory()
    assert automaton.trim().trim().states == automaton.trim().states


@pytest.mark.parametrize(
    "factory", NON_EMPTY_LANGUAGE, ids=lambda f: f.__name__
)
def test_trim_result_is_trim_when_the_language_is_not_empty(factory):
    assert factory().trim().is_trim()


def test_induced_subautomaton(d):
    sub = d.induced_subautomaton({"0", "1"})
    assert sorted(sub.states) == ["0", "1"]
    assert sub.final_states == {"0"}
    assert sub.accepts_input("")
    assert sub.accepts_input("b")
    assert sub.accepts_input("bb")
    assert not sub.accepts_input("a")
    assert not sub.accepts_input("ab")
    assert not sub.accepts_input("aaa")


def test_induced_subautomaton_errors(d):
    with pytest.raises(ValueError):
        d.induced_subautomaton({"1", "2"})
    with pytest.raises(ValueError):
        d.induced_subautomaton({"0", "zz"})
    with pytest.raises(ValueError):
        d.induced_subautomaton(set())


# ------------------------------------------------ components (10)
def test_scc_with_two_components():
    components = two_cycles_dfa().strongly_connected_components()
    assert len(components) == 2
    assert set(components) == {
        frozenset({"1", "2"}),
        frozenset({"3", "4"}),
    }
    assert not two_cycles_dfa().is_strongly_connected()


def test_scc_of_acyclic_and_partial_automata_are_singletons():
    for automaton in (tree_dfa(), partial_dfa()):
        components = automaton.strongly_connected_components()
        assert set(components) == {
            frozenset({state}) for state in automaton.states
        }


def test_scc_of_single_state_automata():
    assert empty_language_dfa().strongly_connected_components() == [
        frozenset({"s"})
    ]
    assert one_state_loop_dfa().is_strongly_connected()


def test_scc_on_an_nfa_with_epsilon_transitions(n):
    assert set(n.strongly_connected_components()) == {
        frozenset({"p"}),
        frozenset({"q"}),
        frozenset({"r"}),
    }
    assert epsilon_cycle_nfa().strongly_connected_components() == [
        frozenset({"s", "t"})
    ]


@pytest.mark.parametrize("factory", ALL_FACTORIES, ids=lambda f: f.__name__)
def test_scc_partition_the_states(factory):
    automaton = factory()
    components = automaton.strongly_connected_components()
    assert set().union(*components) == set(automaton.states)
    assert sum(len(c) for c in components) == len(automaton.states)


# ------------------------------------------------------ cycles (11, 12)
def test_has_cycle():
    assert not tree_dfa().has_cycle()
    assert partial_dfa().has_cycle()
    assert two_cycles_dfa().has_cycle()
    assert empty_language_dfa().has_cycle()
    assert dead_loop_dfa().has_cycle()


def test_has_cycle_from_a_state():
    dfa = partial_dfa()
    assert dfa.has_cycle_from("q0")
    assert dfa.has_cycle_from("q3")
    assert dfa.has_cycle_from("q2")
    assert not dfa.has_cycle_from("q4")
    tree = tree_dfa()
    assert all(not tree.has_cycle_from(state) for state in tree.states)
    loops = dead_loop_dfa()
    assert loops.has_cycle_from("s")
    assert not loops.has_cycle_from("f")
    assert loops.has_cycle_from("u")


def test_epsilon_cycle_is_a_cycle_of_the_graph(n):
    assert epsilon_cycle_nfa().has_cycle()
    assert n.has_cycle()


# --------------------------------------------------- empty, finite (13, 14)
def test_is_empty():
    assert empty_language_dfa().is_empty()
    assert unreachable_final_dfa().is_empty()
    for factory in NON_EMPTY_LANGUAGE:
        assert not factory().is_empty()


def test_is_finite():
    assert tree_dfa().is_finite()
    assert empty_language_dfa().is_finite()
    assert unreachable_final_dfa().is_finite()
    assert not partial_dfa().is_finite()
    assert not one_state_loop_dfa().is_finite()
    assert not two_cycles_dfa().is_finite()
    assert not dead_nfa().is_finite()


def test_cycles_outside_the_useful_part_do_not_make_the_language_infinite():
    automaton = dead_loop_dfa()
    assert automaton.has_cycle()
    assert automaton.is_finite()
    assert automaton.accepts_input("a")
    assert not automaton.accepts_input("aa")


def test_epsilon_cycle_does_not_make_the_language_infinite(n):
    assert epsilon_cycle_nfa().is_finite()
    assert epsilon_cycle_nfa().accepts_input("")
    assert not epsilon_cycle_nfa().is_empty()
    assert not n.is_finite()


# ---------------------------------------------------------- NFA graph
def test_nfa_graph_helpers_see_epsilon_transitions(n):
    assert n.successors_graph("p") == {"p", "q", "r"}
    assert n.successors_graph("q") == {"q"}
    assert n.predecessors_graph("r") == {"p", "r"}
    assert n.predecessors_graph("p") == {"p"}
    assert n.accessible_states() == {"p", "q", "r"}
    assert n.coaccessible_states() == {"p", "q", "r"}
    assert n.is_trim()
    assert n.bfs() == ["p", "q", "r"]
    assert n.dfs() == ["p", "q", "r"]


# ----------------------------------------------------------------- GNFA
def test_generic_algorithms_run_on_a_gnfa(pure_d):
    gnfa = ExtendedGNFA.from_dfa(pure_d)
    assert type(gnfa) is ExtendedGNFA
    assert gnfa.useful_states() == frozenset(gnfa.states)
    assert gnfa.is_trim()
    assert not gnfa.is_empty()
    assert not gnfa.is_finite()
    assert gnfa.trim().states == gnfa.states


# ------------------------------------------- library and ordering
LOT1_NAMES = [
    "predecessors_graph",
    "successors_graph",
    "reachable_states",
    "accessible_states",
    "is_accessible",
    "coaccessible_states",
    "is_coaccessible",
    "useful_states",
    "is_trim",
    "trim",
    "bfs",
    "dfs",
    "has_cycle",
    "has_cycle_from",
    "is_empty",
    "is_finite",
    "strongly_connected_components",
    "is_strongly_connected",
    "induced_subautomaton",
]


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_lot1_names_are_not_defined_by_the_library(cls):
    assert [name for name in LOT1_NAMES if hasattr(cls, name)] == []


def test_sorted_states_is_deterministic_on_mixed_labels():
    labels = [frozenset({"b", "a"}), "z", 3, ("x", 1), -1, "a"]
    assert sorted_states(labels) == [
        -1,
        3,
        "a",
        "z",
        ("x", 1),
        frozenset({"a", "b"}),
    ]
