"""Lot 2: inclusion, equivalence and isomorphism of DFAs."""

import pytest

from dfa_samples import (
    a_star_partial,
    d_bad_transition,
    d_renamed,
    d_with_finals,
    empty_language_ab,
    even_a_four_states,
    three_a_partial,
    two_state_cycle,
    unreachable_state_dfa,
)


# ------------------------------------------------------ inclusion (24)
def test_inclusion_on_the_documentation_fixture(d):
    assert d.is_included_in(d)
    assert d.is_equivalent(d)


def test_inclusion_of_languages_over_a_b():
    three_a, a_star = three_a_partial(), a_star_partial()
    assert three_a.is_included_in(a_star)
    assert not a_star.is_included_in(three_a)


def test_inclusion_in_the_fixture_d(d):
    three_a = three_a_partial()
    assert three_a.is_included_in(d)
    assert not d.is_included_in(three_a)


def test_empty_language_is_included_in_everything(d):
    empty = empty_language_ab()
    assert empty.is_included_in(d)
    assert empty.is_included_in(empty)
    assert not d.is_included_in(empty)


def test_inclusion_refuses_different_alphabets(d):
    with pytest.raises(ValueError):
        d.is_included_in(even_a_four_states())
    with pytest.raises(ValueError):
        d.is_equivalent(even_a_four_states())


def test_inclusion_accepts_a_plain_library_dfa(d, pure_d):
    assert d.is_included_in(pure_d)
    assert d.is_equivalent(pure_d)


# ------------------------------------------------------ equality (25)
def test_equivalence_of_different_automata_of_the_same_language():
    original = even_a_four_states()
    assert original.is_equivalent(original.minimize())
    assert original.minimize().is_equivalent(original)


def test_equivalence_detects_different_languages(d):
    assert d.is_equivalent(d.minimize(keep_original_names=True))
    assert not d.is_equivalent(d.complement())
    assert not a_star_partial().is_equivalent(three_a_partial())


def test_equivalence_with_the_complement_of_the_complement(d):
    assert d.complement().complement().is_equivalent(d)


# ------------------------------------------------- isomorphism (26)
def test_isomorphism_on_the_documentation_fixture(d):
    assert d.is_isomorphic_to(d.minimize(keep_original_names=True))


def test_isomorphism_up_to_renaming(d):
    assert d.is_isomorphic_to(d_renamed())
    assert d_renamed().is_isomorphic_to(d)
    assert d.minimize().is_isomorphic_to(d)


def test_isomorphism_fails_when_the_final_states_differ(d):
    assert not d.is_isomorphic_to(d_with_finals({"1"}))


def test_isomorphism_fails_when_a_transition_differs(d):
    assert not d.is_isomorphic_to(d_bad_transition())
    assert not d_bad_transition().is_isomorphic_to(d)


def test_isomorphism_fails_for_automata_of_different_size():
    original = even_a_four_states()
    assert original.is_equivalent(original.minimize())
    assert not original.is_isomorphic_to(
        original.minimize(keep_original_names=True)
    )


def test_isomorphism_fails_for_different_alphabets(d):
    assert not d.is_isomorphic_to(even_a_four_states())


def test_isomorphism_compares_the_accessible_parts_only():
    assert unreachable_state_dfa().is_isomorphic_to(two_state_cycle())


def test_isomorphism_of_the_trimmed_and_minimised_fixture(d):
    assert d.trim().minimize().is_isomorphic_to(d.minimize())
