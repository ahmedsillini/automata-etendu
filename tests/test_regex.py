"""Lot 5: syntax tree, parser, derivatives, simplification."""

import re

import pytest

from automata_extensions.fa import ExtendedNFA
from automata_extensions.regex import (
    Concat,
    Empty,
    Epsilon,
    RegexSyntaxError,
    Star,
    Symbol,
    Union,
    UnsupportedRegexOperator,
    parse_regex,
)
from nfa_samples import all_words

A, B, C = Symbol("a"), Symbol("b"), Symbol("c")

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


def python_matches(pattern, word):
    return re.fullmatch(pattern, word) is not None


# ------------------------------------------------------------- parser
def test_parser_precedence_and_associativity():
    assert parse_regex("a|b") == Union(A, B)
    assert parse_regex("ab") == Concat(A, B)
    assert parse_regex("abc") == Concat(Concat(A, B), C)
    assert parse_regex("a|b|c") == Union(Union(A, B), C)
    assert parse_regex("ab*") == Concat(A, Star(B))
    assert parse_regex("a|bc") == Union(A, Concat(B, C))
    assert parse_regex("(a|b)*a") == Concat(Star(Union(A, B)), A)


def test_parser_postfix_operators_and_empty_word():
    assert parse_regex("a+") == Concat(A, Star(A))
    assert parse_regex("a?") == Union(Epsilon(), A)
    assert parse_regex("a**") == Star(Star(A))
    assert parse_regex("()") == Epsilon()
    assert parse_regex("") == Epsilon()
    assert parse_regex("a|") == Union(A, Epsilon())
    assert parse_regex("\u2205") == Empty()


def test_parser_escapes():
    assert parse_regex(r"\*") == Symbol("*")
    assert parse_regex(r"\&") == Symbol("&")
    assert parse_regex(r"a\|b") == Concat(Concat(A, Symbol("|")), B)
    assert parse_regex(r"\\") == Symbol("\\")


@pytest.mark.parametrize("text", ["(a", "a)", "*a", "a|*", "a\\", "+", "(a|"])
def test_parser_rejects_malformed_expressions(text):
    with pytest.raises(RegexSyntaxError):
        parse_regex(text)


@pytest.mark.parametrize("text", ["a&b", "a.b", "a^b", "a{2}", "a}"])
def test_parser_flags_the_operators_left_to_the_library(text):
    with pytest.raises(UnsupportedRegexOperator):
        parse_regex(text)
    with pytest.raises(RegexSyntaxError):
        parse_regex(text)


def test_printing():
    assert str(parse_regex("a|bc")) == "a|bc"
    assert str(parse_regex("(a|b)*a")) == "(a|b)*a"
    assert str(Concat(Union(A, B), A)) == "(a|b)a"
    assert str(Star(Concat(A, B))) == "(ab)*"
    assert str(Star(A)) == "a*"
    assert str(Epsilon()) == "()"
    assert str(Empty()) == "\u2205"
    assert str(Symbol("*")) == r"\*"


@pytest.mark.parametrize("text", REGEXES + ["a**", "a|", "a+", r"\*a"])
def test_printing_is_a_fixed_point_of_parsing(text):
    tree = parse_regex(text)
    reparsed = parse_regex(str(tree))
    assert str(reparsed) == str(tree)
    for word in all_words("ab", 4):
        assert reparsed.matches(word) == tree.matches(word)


# ------------------------------------------------------ nullable (49)
def test_nullable():
    for text in ("a*", "a|()", "a*b*", "()", "a?", "(a|b)*"):
        assert parse_regex(text).nullable(), text
    for text in ("a", "ab", "a+", "a|b", "(a|b)a"):
        assert not parse_regex(text).nullable(), text
    assert not Empty().nullable()
    assert Epsilon().nullable()


def test_symbols():
    assert parse_regex("(a|b)*c").symbols() == {"a", "b", "c"}
    assert parse_regex("()").symbols() == frozenset()
    assert Empty().symbols() == frozenset()


# --------------------------------------------------- simplification
def test_simplify_rules():
    assert Union(Empty(), A).simplify() == A
    assert Union(A, Empty()).simplify() == A
    assert Union(A, A).simplify() == A
    assert Union(B, A).simplify() == Union(A, B)
    assert Union(Union(A, B), Union(B, A)).simplify() == Union(A, B)
    assert Union(Empty(), Empty()).simplify() == Empty()
    assert parse_regex("c|b|a|b").simplify() == Union(Union(A, B), C)
    assert str(parse_regex("c|b|a|b").simplify()) == "a|b|c"
    assert Concat(Epsilon(), A).simplify() == A
    assert Concat(A, Epsilon()).simplify() == A
    assert Concat(Empty(), A).simplify() == Empty()
    assert Concat(A, Empty()).simplify() == Empty()
    assert Star(Star(A)).simplify() == Star(A)
    assert Star(Empty()).simplify() == Epsilon()
    assert Star(Epsilon()).simplify() == Epsilon()


@pytest.mark.parametrize("text", REGEXES)
def test_simplify_is_idempotent_and_keeps_the_language(text):
    tree = parse_regex(text)
    simplified = tree.simplify()
    assert simplified.simplify() == simplified
    for word in all_words("ab", 4):
        assert simplified.matches(word) == python_matches(text, word)


# -------------------------------------------------- derivatives (49)
def test_derivative_rules_without_simplification():
    star = Star(A)
    assert Empty().derivative("a", simplify=False) == Empty()
    assert Epsilon().derivative("a", simplify=False) == Empty()
    assert A.derivative("a", simplify=False) == Epsilon()
    assert A.derivative("b", simplify=False) == Empty()
    assert Union(A, B).derivative("a", simplify=False) == Union(
        Epsilon(), Empty()
    )
    assert Concat(A, B).derivative("a", simplify=False) == Concat(
        Epsilon(), B
    )
    assert star.derivative("a", simplify=False) == Concat(Epsilon(), star)
    nullable_left = Concat(Star(A), B)
    assert nullable_left.derivative("b", simplify=False) == Union(
        Concat(Concat(Empty(), Star(A)), B), Epsilon()
    )


def test_simplified_derivatives():
    tree = parse_regex("ab*")
    assert tree.derivative("a") == parse_regex("b*")
    assert tree.derivative("b") == Empty()
    other = parse_regex("(a|b)*a")
    assert str(other.derivative("a")) == "()|(a|b)*a"
    assert other.derivative("b") == other


def test_derivative_by_a_word():
    tree = parse_regex("ab*")
    assert tree.derivative_word("ab") == Star(B)
    assert tree.derivative_word("abbb") == Star(B)
    assert tree.derivative_word("ba") == Empty()
    assert tree.derivative_word("") == tree


@pytest.mark.parametrize("text", REGEXES)
def test_matches_agrees_with_python(text):
    tree = parse_regex(text)
    for word in all_words("ab", 5):
        assert tree.matches(word) == python_matches(text, word), word


# ------------------------------------------------ direct DFA (49)
def test_to_dfa_state_counts():
    star = parse_regex("a*").to_dfa({"a"})
    assert len(star.states) == 1
    assert star.accepts_input("")
    assert star.accepts_input("aaa")
    pair = parse_regex("ab").to_dfa({"a", "b"})
    assert len(pair.states) == 4
    assert pair.initial_state == parse_regex("ab")
    assert len(pair.final_states) == 1
    assert pair.is_complete()


@pytest.mark.parametrize("text", REGEXES)
def test_to_dfa_agrees_with_python_and_with_thompson(text):
    dfa = parse_regex(text).to_dfa({"a", "b"})
    assert dfa.is_complete()
    for word in all_words("ab", 5):
        assert dfa.accepts_input(word) == python_matches(text, word), word
    thompson = ExtendedNFA.from_regex(text, input_symbols={"a", "b"})
    assert dfa.is_equivalent(thompson.determinize())


def test_to_dfa_default_alphabet_and_minimisation():
    dfa = parse_regex("(a|b)*a").to_dfa()
    assert dfa.input_symbols == {"a", "b"}
    assert len(dfa.minimize().states) == 2
