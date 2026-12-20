"""Lot 3: DOT, TikZ, LaTeX and Graphviz exports."""

import shutil

import pytest

from automata_extensions.fa import ExtendedDFA
from dfa_samples import two_state_cycle


def need_graphviz():
    """Return the graphviz module, or skip the test."""
    module = pytest.importorskip("graphviz")
    if shutil.which("dot") is None:
        pytest.skip("the Graphviz dot program is not on the PATH")
    return module


# ----------------------------------------------------------- DOT (40)
def test_dot_documentation_example(d):
    assert d.dot().splitlines() == [
        "digraph {",
        "\trankdir=LR",
        "\t__start__ [shape=point style=invis]",
        "\t__start__ -> s0",
        "\ts0 [label=0 shape=doublecircle]",
        "\ts1 [label=1 shape=circle]",
        "\ts2 [label=2 shape=circle]",
        "\ts0 -> s0 [label=b]",
        "\ts0 -> s1 [label=a]",
        "\ts1 -> s1 [label=b]",
        "\ts1 -> s2 [label=a]",
        "\ts2 -> s0 [label=a]",
        "\ts2 -> s2 [label=b]",
        "}",
    ]
    assert d.dot().endswith("}\n")


def test_dot_of_an_nfa_shows_epsilon_transitions(n):
    assert n.dot().splitlines() == [
        "digraph {",
        "\trankdir=LR",
        "\t__start__ [shape=point style=invis]",
        "\t__start__ -> s0",
        "\ts0 [label=p shape=circle]",
        "\ts1 [label=q shape=doublecircle]",
        "\ts2 [label=r shape=doublecircle]",
        "\ts0 -> s0 [label=a]",
        "\ts0 -> s1 [label=a]",
        '\ts0 -> s2 [label="\u03b5"]',
        "\ts1 -> s1 [label=b]",
        "\ts2 -> s2 [label=a]",
        "}",
    ]


def test_dot_merges_parallel_edges():
    automaton = ExtendedDFA(
        states={"s"},
        input_symbols={"a", "b"},
        transitions={"s": {"a": "s", "b": "s"}},
        initial_state="s",
        final_states={"s"},
    )
    assert '\ts0 -> s0 [label="a,b"]' in automaton.dot().splitlines()


def test_dot_labels_of_sets_are_sorted_and_quoted(d, n):
    minimal = d.minimize().dot()
    assert '\ts0 [label="{0}" shape=doublecircle]' in minimal.splitlines()
    assert 'label="{p, r}"' in n.determinize().dot()
    assert 'label="{}"' in n.determinize().dot()


def test_dot_is_deterministic(n):
    assert n.determinize().dot() == n.determinize().dot()


# ------------------------------------------------------------ TikZ (41)
def test_tikz_structure(d):
    code = d.tikz()
    assert code.startswith("\\begin{tikzpicture}")
    assert code.endswith("\\end{tikzpicture}")
    assert code.count("\\node[") == 3
    assert code.count("accepting") == 1
    assert code.count("initial") == 1
    assert code.count("loop above") == 3
    assert "bend left" not in code
    assert "\\node[state,initial,accepting] (s0) at (0,0) {0};" in code
    assert code.count("\\path") == 1
    assert code.rstrip().count(";") == 4


def test_tikz_bends_the_two_edges_of_a_two_cycle():
    code = two_state_cycle().tikz()
    assert code.count("bend left") == 2
    assert "loop above" not in code


def test_tikz_of_an_nfa_uses_varepsilon(n):
    assert "\\varepsilon" in n.tikz()


def test_tikz_escapes_latex_characters():
    automaton = ExtendedDFA(
        states={"q_1"},
        input_symbols={"a"},
        transitions={"q_1": {"a": "q_1"}},
        initial_state="q_1",
        final_states={"q_1"},
    )
    assert "{q\\_1}" in automaton.tikz()


def test_latex_is_a_standalone_document(d):
    document = d.latex()
    assert document.startswith("\\documentclass")
    assert "\\usetikzlibrary{automata}" in document
    assert "\\begin{document}" in document
    assert d.tikz() in document
    assert document.endswith("\\end{document}\n")


# ------------------------------------------- Graphviz (skipped if absent)
def test_graph_returns_a_digraph(d):
    module = need_graphviz()
    drawing = d.graph()
    assert isinstance(drawing, module.Digraph)
    assert "digraph" in drawing.source


def test_svg_png_pdf(d, tmp_path):
    need_graphviz()
    assert "<svg" in d.svg()
    assert d.png().startswith(b"\x89PNG")
    assert d.pdf().startswith(b"%PDF")
    target = tmp_path / "automaton.svg"
    content = d.svg(filename=str(target))
    assert target.read_bytes().decode("utf-8") == content
