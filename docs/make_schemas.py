"""Draw the schemas used by the README (needs Graphviz).

Run it from the project folder: python docs/make_schemas.py
"""

import pathlib
import sys

from automata_extensions.fa import ExtendedDFA, ExtendedNFA

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "schemas"


def build():
    """The automata to draw, by file name."""
    d = ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "2", "b": "1"},
            "2": {"a": "0", "b": "2"},
        },
        initial_state="0",
        final_states={"0"},
    )
    n = ExtendedNFA(
        states={"p", "q", "r"},
        input_symbols={"a", "b"},
        transitions={
            "p": {"a": {"p", "q"}, "": {"r"}},
            "q": {"b": {"q"}},
            "r": {"a": {"r"}},
        },
        initial_state="p",
        final_states={"q", "r"},
    )
    partial = ExtendedDFA(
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
    even4 = ExtendedDFA(
        states={"0", "1", "2", "3"},
        input_symbols={"a"},
        transitions={
            "0": {"a": "1"},
            "1": {"a": "2"},
            "2": {"a": "3"},
            "3": {"a": "0"},
        },
        initial_state="0",
        final_states={"0", "2"},
    )
    even_b = ExtendedDFA(
        states={"e", "o"},
        input_symbols={"a", "b"},
        transitions={
            "e": {"a": "e", "b": "o"},
            "o": {"a": "o", "b": "e"},
        },
        initial_state="e",
        final_states={"e"},
    )
    ends_ab = ExtendedDFA(
        states={"s0", "s1", "s2"},
        input_symbols={"a", "b"},
        transitions={
            "s0": {"a": "s1", "b": "s0"},
            "s1": {"a": "s1", "b": "s2"},
            "s2": {"a": "s1", "b": "s0"},
        },
        initial_state="s0",
        final_states={"s2"},
    )
    return {
        "d": d,
        "n": n,
        "partial_before": partial,
        "partial_after": partial.trim(),
        "even4_before": even4,
        "even4_after": even4.minimize(keep_original_names=True),
        "n_determinized": n.determinize(),
        "thompson": ExtendedNFA.from_regex(
            "(a|b)*a", input_symbols={"a", "b"}
        ),
        "product": d.intersection(even_b),
        "reverse": ends_ab.reverse(),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    automata = build()
    for name, automaton in automata.items():
        with open(OUT / (name + ".dot"), "w", encoding="utf-8") as handle:
            handle.write(automaton.dot())
    print("written %d .dot files in docs/schemas" % len(automata))
    try:
        for name, automaton in automata.items():
            automaton.svg(filename=str(OUT / (name + ".svg")))
            print("written docs/schemas/%s.svg" % name)
    except Exception as error:
        print("Could not draw the SVG files: %s" % error)
        print("Install the graphviz package and the Graphviz program, then")
        print("run again: python docs/make_schemas.py")
        return 1
    page = HERE / "animation_example.html"
    with open(page, "w", encoding="utf-8") as handle:
        handle.write(automata["d"].animate("aaabb"))
    print("written docs/animation_example.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
