"""Skeleton tests: structure, conventions, patch (infrastructure batch)."""

import gc
import importlib
import inspect
from pathlib import Path

import pytest
from automata.fa.dfa import DFA
from automata.fa.fa import FA
from automata.fa.gnfa import GNFA
from automata.fa.nfa import NFA

import automata_extensions
from automata_extensions.fa import (
    ExtendedDFA,
    ExtendedFA,
    ExtendedGNFA,
    ExtendedNFA,
    dfa_mixins,
    fa_mixins,
    nfa_mixins,
)
from automata_extensions.utils.patches import (
    is_cached_method_patched,
    patch_cached_method,
)


def _classes(package):
    return [getattr(package, name) for name in package.__all__]


FA_MIXINS = _classes(fa_mixins)
DFA_MIXINS = _classes(dfa_mixins)
NFA_MIXINS = _classes(nfa_mixins)
ALL_MIXINS = FA_MIXINS + DFA_MIXINS + NFA_MIXINS

CASES = [
    (ExtendedDFA, DFA, FA_MIXINS + DFA_MIXINS),
    (ExtendedNFA, NFA, FA_MIXINS + NFA_MIXINS),
    (ExtendedGNFA, GNFA, FA_MIXINS),
]


# ------------------------------------------------------------ architecture
def test_import_paths_give_the_same_classes():
    from automata_extensions.fa.dfa import ExtendedDFA as from_module

    assert from_module is ExtendedDFA


def test_mixin_names_are_unique():
    names = [mixin.__name__ for mixin in ALL_MIXINS]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("mixin", ALL_MIXINS, ids=lambda m: m.__name__)
def test_mixin_conventions(mixin):
    assert mixin.__name__.endswith("Mixin")
    assert "__init__" not in vars(mixin)
    assert vars(mixin).get("__slots__") == ()


@pytest.mark.parametrize(
    "extended, base, mixins", CASES, ids=["DFA", "NFA", "GNFA"]
)
def test_mixins_precede_the_library_class(extended, base, mixins):
    mro = extended.__mro__
    assert issubclass(extended, ExtendedFA)
    assert issubclass(extended, base)
    assert issubclass(extended, FA)
    assert mro.index(ExtendedFA) < mro.index(base)
    for mixin in mixins:
        assert mixin in mro
        assert mro.index(mixin) < mro.index(base)


def test_specific_mixins_have_priority_over_generic_ones():
    for extended, specific in ((ExtendedDFA, DFA_MIXINS),
                               (ExtendedNFA, NFA_MIXINS)):
        mro = extended.__mro__
        for mixin in specific:
            assert mro.index(mixin) < mro.index(ExtendedFA)


def test_specific_mixins_stay_in_their_own_automaton_class():
    for mixin in DFA_MIXINS:
        assert not issubclass(ExtendedNFA, mixin)
        assert not issubclass(ExtendedGNFA, mixin)
    for mixin in NFA_MIXINS:
        assert not issubclass(ExtendedDFA, mixin)
        assert not issubclass(ExtendedGNFA, mixin)


# --------------------------------------------------- library left untouched
def test_library_is_not_inside_the_extension_package():
    package_dir = Path(automata_extensions.__file__).resolve().parent
    for cls in (DFA, NFA, GNFA):
        library_file = Path(inspect.getfile(cls)).resolve()
        assert package_dir not in library_file.parents


@pytest.mark.parametrize("cls", [DFA, NFA, GNFA], ids=lambda c: c.__name__)
def test_library_classes_are_not_monkey_patched(cls):
    for name in ("accessible_states", "coaccessible_states",
                 "useful_states", "trim"):
        assert not hasattr(cls, name)


# ----------------------------------------------------------------- fixtures
def test_fixture_d(d):
    assert d.accepts_input("")
    assert d.accepts_input("aaa")
    assert d.accepts_input("abab" + "a")  # three a
    assert not d.accepts_input("aa")
    assert not d.accepts_input("bab")
    assert list(d.read_input_stepwise("aaa")) == ["0", "1", "2", "0"]


def test_fixture_n(n):
    assert n.accepts_input("")
    assert n.accepts_input("a")
    assert n.accepts_input("ab")
    assert n.accepts_input("aab")
    assert not n.accepts_input("b")
    assert not n.accepts_input("ba")
    assert list(n.read_input_stepwise("a")) == [
        frozenset({"p", "r"}),
        frozenset({"p", "q", "r"}),
    ]


# ------------------------------------------- input_parameters and copy
def test_input_parameters_collects_slots_over_the_mro(d):
    assert set(d.input_parameters) == {
        "states",
        "input_symbols",
        "transitions",
        "initial_state",
        "final_states",
        "allow_partial",
    }


@pytest.mark.parametrize("name", ["d", "n"])
def test_input_parameters_rebuild_the_same_parameters(name, request):
    automaton = request.getfixturevalue(name)
    rebuilt = type(automaton)(**automaton.input_parameters)
    assert rebuilt.input_parameters == automaton.input_parameters


def test_copy_returns_a_new_object_of_the_same_class(d, n):
    d2 = d.copy()
    assert d2 is not d
    assert type(d2) is ExtendedDFA
    assert d2 == d
    n2 = n.copy()
    assert n2 is not n
    assert type(n2) is ExtendedNFA
    assert n2.input_parameters == n.input_parameters


# --------------------------------------------------------- cached_method
def test_cached_method_patch_is_active_and_idempotent():
    assert is_cached_method_patched() is True
    assert patch_cached_method() is False


def test_chained_call_on_a_temporary_object(d):
    for _ in range(50):
        gc.collect()
        assert (d - d).isempty()


def test_chained_call_works_on_the_pure_library_class(pure_d):
    for _ in range(50):
        gc.collect()
        assert (pure_d - pure_d).isempty()


# ------------------------------------------------------------ stub modules
@pytest.mark.parametrize(
    "module",
    [
        "automata_extensions.pda",
        "automata_extensions.pda.dpda",
        "automata_extensions.pda.mixins.libs",
        "automata_extensions.tm",
        "automata_extensions.tm.dtm",
        "automata_extensions.tm.mixins.libs",
        "automata_extensions.regex",
        "automata_extensions.regex.regex",
        "automata_extensions.regex.mixins.libs",
        "automata_extensions.grammar",
        "automata_extensions.grammar.grammar",
    ],
)
def test_skeleton_modules_are_importable(module):
    importlib.import_module(module)
