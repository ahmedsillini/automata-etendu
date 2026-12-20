"""Lot 7: Arden's lemma and systems of rational equations."""

import pytest

from automata_extensions.regex import (
    CONSTANT,
    EquationSystem,
    arden,
    parse_regex,
)
from dfa_samples import (
    a_star_partial,
    ab_astar_dfa,
    empty_language_ab,
    three_a_partial,
)
from nfa_samples import (
    chain_epsilon_nfa,
    ends_with_ab_nfa,
    epsilon_cycle_nfa,
)

EPS = "\u03b5"
EMPTY = "\u2205"

SAMPLES = [
    a_star_partial,
    three_a_partial,
    ab_astar_dfa,
    empty_language_ab,
    ends_with_ab_nfa,
    chain_epsilon_nfa,
    epsilon_cycle_nfa,
]


def equivalent(first, second, alphabet):
    left = parse_regex(first).to_dfa(alphabet)
    right = parse_regex(second).to_dfa(alphabet)
    return left.is_equivalent(right)


def text_of(value):
    if value is None:
        return EMPTY
    return value or "()"


def check_solution(automaton, order=None):
    """The solution satisfies every equation of the system."""
    system = automaton.equation_system(order)
    values = system.solve()
    for variable in system.order:
        parts = []
        for key, label in system.equations[variable].items():
            if label is None:
                continue
            coefficient = text_of(label)
            if key is CONSTANT:
                parts.append(coefficient)
            elif values[key] is not None:
                parts.append("(%s)(%s)" % (coefficient, text_of(values[key])))
        right = "|".join(parts) if parts else EMPTY
        left = text_of(values[variable])
        assert equivalent(left, right, automaton.input_symbols), (
            variable,
            left,
            right,
        )


# ------------------------------------------------------- lemma (item 57)
def test_arden_exact_values():
    assert arden("a", "b") == "a*b"
    assert arden("ab", "c") == "(ab)*c"
    assert arden("(a|b)", "c") == "((a|b))*c"
    assert arden("a", "") == "a*"
    assert arden("", "b") == "b"
    assert arden(None, "b") == "b"
    assert arden("a", None) is None
    assert arden(None, None) is None


@pytest.mark.parametrize(
    "coefficient, constant",
    [
        ("a", "b"),
        ("ab", "c"),
        ("a|b", "c"),
        ("a", ""),
        ("", "b"),
        ("a*", "b"),
        ("a", "(b|c)"),
    ],
)
def test_arden_solution_satisfies_the_equation(coefficient, constant):
    solution = arden(coefficient, constant)
    equation = "(%s)(%s)|(%s)" % (
        coefficient or "()",
        solution or "()",
        constant or "()",
    )
    assert equivalent(solution, equation, set("abc"))


# ------------------------------------------------- system (item 58)
def test_equation_system_of_the_documentation_fixture(d):
    system = d.equation_system()
    assert isinstance(system, EquationSystem)
    assert system.order == ("0", "1", "2")
    assert system.equations["0"] == {"0": "b", "1": "a", CONSTANT: ""}
    assert system.equations["1"] == {"1": "b", "2": "a"}
    assert system.equations["2"] == {"0": "a", "2": "b"}
    assert str(system) == (
        "X0 = bX0 | aX1 | " + EPS + "\nX1 = bX1 | aX2\nX2 = aX0 | bX2"
    )


def test_solution_of_the_documentation_fixture(d):
    values = d.equation_system().solve()
    assert values["0"] == "b*(ab*a((ab*ab*a|b))*ab*|())"
    assert values["1"] == "b*a((ab*ab*a|b))*ab*"
    assert values["2"] == "((ab*ab*a|b))*ab*"
    assert d.to_regex_arden() == values["0"]


def test_equation_system_of_an_nfa_with_epsilon_transitions(n):
    system = n.equation_system()
    assert system.order == ("p", "q", "r")
    assert system.equations["p"] == {"r": "", "p": "a", "q": "a"}
    assert system.equations["q"] == {"q": "b", CONSTANT: ""}
    assert system.equations["r"] == {"r": "a", CONSTANT: ""}


def test_equation_system_orders(d):
    system = d.equation_system(order=["2", "1", "0"])
    assert system.order == ("2", "1", "0")
    assert system.solve()["0"] is not None
    with pytest.raises(ValueError):
        d.equation_system(order=["0", "1"])
    with pytest.raises(ValueError):
        d.equation_system(order=["0", "1", "1"])


def test_a_system_can_be_solved_in_another_order(d):
    system = d.equation_system()
    for order in (["2", "1", "0"], ["1", "0", "2"]):
        values = system.solve(order=order)
        assert equivalent(
            values["0"], d.to_regex_arden(), d.input_symbols
        )
    with pytest.raises(ValueError):
        system.solve(order=["0", "1"])


def test_solution_of_the_fixtures_satisfies_every_equation(d, n):
    check_solution(d)
    check_solution(d, ["2", "1", "0"])
    check_solution(n)
    check_solution(n, ["r", "q", "p"])


@pytest.mark.parametrize("make", SAMPLES, ids=lambda f: f.__name__)
def test_solution_satisfies_every_equation(make):
    check_solution(make())


def test_a_hand_made_system():
    system = EquationSystem(
        ("x", "y"),
        {
            "x": {"x": "a", "y": "b"},
            "y": {"y": "c", CONSTANT: ""},
        },
    )
    assert system.solve() == {"x": "a*bc*", "y": "c*"}
    assert str(system) == "Xx = aXx | bXy\nXy = cXy | " + EPS


def test_a_system_without_solution_has_the_empty_set_as_value():
    system = EquationSystem(("x",), {"x": {"x": "a"}})
    assert system.solve() == {"x": None}
    assert str(system) == "Xx = aXx"


def test_system_validation_and_immutability():
    with pytest.raises(ValueError):
        EquationSystem(["x"], {"y": {}})
    with pytest.raises(ValueError):
        EquationSystem(["x", "x"], {"x": {}})
    with pytest.raises(ValueError):
        EquationSystem(["x"], {"x": {"z": "a"}})
    equations = {"x": {"x": "a"}}
    system = EquationSystem(["x"], equations)
    equations["x"]["x"] = "b"
    assert system.equations == {"x": {"x": "a"}}
    with pytest.raises(AttributeError):
        system.order = ()


def test_names_are_used_when_printing():
    system = EquationSystem(
        ("x",), {"x": {"x": "a", CONSTANT: ""}}, names={"x": "S"}
    )
    assert str(system) == "XS = aXS | " + EPS
