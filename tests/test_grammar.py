"""Lot 6: the Grammar class, its text format and its derivations."""

import pytest

from automata_extensions.grammar import DerivationStep, Grammar

EPS = "\u03b5"


# ----------------------------------------------------------- construction
def test_construction_infers_variables_and_terminals():
    grammar = Grammar({"S": [("a", "S"), ("b",)]}, "S")
    assert grammar.variables == {"S"}
    assert grammar.terminals == {"a", "b"}
    assert grammar.start == "S"
    assert grammar.productions == {"S": (("a", "S"), ("b",))}


def test_construction_with_explicit_terminals():
    grammar = Grammar({"S": [("a",)]}, "S", terminals={"a", "b"})
    assert grammar.terminals == {"a", "b"}


def test_construction_errors():
    with pytest.raises(ValueError):
        Grammar({"S": [("a",)]}, "X")
    with pytest.raises(ValueError):
        Grammar({"S": [("a",)]}, "S", terminals={"S"})
    with pytest.raises(ValueError):
        Grammar({"S": [("a", "c")]}, "S", terminals={"a"})


def test_a_variable_without_alternative_is_allowed():
    grammar = Grammar({"A": [("a", "B")], "B": []}, "A")
    assert grammar.productions["B"] == ()


def test_a_grammar_is_immutable_and_hashable():
    grammar = Grammar({"S": [("a", "S"), ()]}, "S")
    with pytest.raises(AttributeError):
        grammar.start = "X"
    same = Grammar({"S": [("a", "S"), ()]}, "S")
    other = Grammar({"S": [("b", "S"), ()]}, "S")
    assert grammar == same
    assert hash(grammar) == hash(same)
    assert grammar != other
    assert len({grammar, same, other}) == 2


# ------------------------------------------------------------ text format
def test_from_string_basic():
    grammar = Grammar.from_string("S -> aS | b")
    assert grammar == Grammar({"S": [("a", "S"), ("b",)]}, "S")


def test_from_string_alternative_arrow_and_empty_word():
    expected = Grammar({"S": [("a", "S"), ()]}, "S")
    assert Grammar.from_string("S -> aS | " + EPS) == expected
    assert Grammar.from_string("S -> aS | eps") == expected
    assert Grammar.from_string("S -> aS |") == expected
    assert Grammar.from_string("S \u2192 aS | " + EPS) == expected


def test_from_string_several_lines_comments_and_start():
    text = "# a comment\nA -> bA | " + EPS + "\n\nS -> aS | A\nA -> c\n"
    grammar = Grammar.from_string(text)
    assert grammar.start == "A"
    assert grammar.productions["A"] == (("b", "A"), (), ("c",))
    assert grammar.productions["S"] == (("a", "S"), ("A",))
    assert Grammar.from_string(text, start="S").start == "S"


def test_from_string_words_and_no_alternative():
    grammar = Grammar.from_string("S -> ab S | c")
    assert grammar.terminals == {"ab", "c"}
    assert grammar.productions["S"] == (("ab", "S"), ("c",))
    empty = Grammar.from_string("A -> aB\nB -> \u2205")
    assert empty.productions["B"] == ()


@pytest.mark.parametrize(
    "text", ["", "   \n# only a comment", "S aS", "-> a", "S T -> a"]
)
def test_from_string_errors(text):
    with pytest.raises(ValueError):
        Grammar.from_string(text)


def test_str_and_round_trip():
    assert str(Grammar.from_string("S -> aS | b")) == "S -> aS | b"
    grammar = Grammar.from_string("S -> aS | " + EPS)
    assert str(grammar) == "S -> aS | " + EPS
    spaced = Grammar({"q0": [("a", "q1")], "q1": [()]}, "q0")
    assert str(spaced) == "q0 -> a q1\nq1 -> " + EPS
    assert Grammar.from_string(str(spaced)) == spaced
    dead = Grammar({"A": [("a", "B")], "B": []}, "A")
    assert str(dead) == "A -> aB\nB -> \u2205"
    assert Grammar.from_string(str(dead)) == dead


def test_str_puts_the_start_variable_first():
    grammar = Grammar({"A": [("a",)], "S": [("A",)], "B": [()]}, "S")
    assert str(grammar).splitlines()[0].startswith("S ->")
    assert [line[0] for line in str(grammar).splitlines()] == ["S", "A", "B"]


# ----------------------------------------------------------- right-linear
def test_is_right_linear():
    assert Grammar.from_string("S -> aS | b").is_right_linear()
    assert Grammar.from_string("S -> abS | " + EPS).is_right_linear()
    assert Grammar.from_string("S -> A | b\nA -> aA | eps").is_right_linear()
    assert not Grammar.from_string("S -> aSb | eps").is_right_linear()
    assert not Grammar.from_string("S -> Sa | b").is_right_linear()
    assert not Grammar.from_string("S -> AB\nA -> a\nB -> b").is_right_linear()


def test_linear_parts():
    grammar = Grammar.from_string("S -> abS | c")
    assert grammar.linear_parts(("a", "b", "S")) == (("a", "b"), "S")
    assert grammar.linear_parts(("c",)) == (("c",), None)
    assert grammar.linear_parts(()) == ((), None)
    assert grammar.linear_parts(("S", "c")) is None


# -------------------------------------------------------------- derivations
def test_generates():
    grammar = Grammar.from_string("S -> aS | b")
    for word in ("b", "ab", "aab", "aaaab"):
        assert grammar.generates(word)
    for word in ("", "a", "ba", "abb", "c"):
        assert not grammar.generates(word)


def test_derive_builds_the_sequence_of_forms():
    grammar = Grammar.from_string("S -> aS | b")
    step = grammar.derive("aab")
    assert isinstance(step, DerivationStep)
    assert step.sequence() == "S => aS => aaS => aab"
    assert str(step) == step.sequence()
    assert step.word() == "aab"
    assert step.is_complete()
    assert step.rules() == [
        ("S", ("a", "S")),
        ("S", ("a", "S")),
        ("S", ("b",)),
    ]
    assert grammar.derive("b").sequence() == "S => b"


def test_derivation_steps_are_linked():
    step = Grammar.from_string("S -> aS | b").derive("ab")
    chain = step.steps()
    assert [item.text() for item in chain] == ["S", "aS", "ab"]
    assert chain[-1] is step
    assert step.previous is chain[1]
    assert chain[0].previous is None
    assert chain[0].rule is None
    assert [item.word() for item in chain] == ["", "a", "ab"]
    assert [item.is_complete() for item in chain] == [False, False, True]


def test_derive_the_empty_word():
    grammar = Grammar.from_string("S -> aS | eps")
    step = grammar.derive("")
    assert step.sequence() == "S => " + EPS
    assert step.word() == ""


def test_derive_rejects_words_that_are_not_generated():
    grammar = Grammar.from_string("S -> aS | b")
    for word in ("", "a", "ba"):
        with pytest.raises(ValueError):
            grammar.derive(word)


def test_derive_refuses_a_grammar_that_is_not_right_linear():
    grammar = Grammar.from_string("S -> aSb | eps")
    with pytest.raises(ValueError):
        grammar.derive("ab")
    with pytest.raises(ValueError):
        grammar.generates("ab")


def test_derive_finds_a_shortest_derivation():
    grammar = Grammar.from_string("S -> A | aS | b\nA -> b")
    assert grammar.derive("b").rules() == [("S", ("b",))]
    assert grammar.derive("ab").sequence() == "S => aS => ab"


def test_derive_terminates_on_cycles_of_unit_productions():
    grammar = Grammar.from_string("S -> A | b\nA -> S | eps")
    assert grammar.derive("").sequence() == "S => A => " + EPS
    assert not grammar.generates("a")
    assert grammar.generates("b")


def test_derive_with_words_as_terminals():
    grammar = Grammar.from_string("S -> ab S | c")
    assert grammar.generates(["ab", "ab", "c"])
    assert not grammar.generates("abc")
    assert grammar.derive(["ab", "c"]).sequence() == "S => ab S => ab c"
