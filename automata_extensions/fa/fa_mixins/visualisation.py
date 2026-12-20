"""Module visualisation: defines VisualisationMixin."""

import itertools
import math
import re
from typing import Any, List, Optional, Tuple

from ...utils.ordering import sorted_states

EPSILON = "\u03b5"
_PLAIN_ID = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_NUMBER = re.compile(r"-?(\.[0-9]+|[0-9]+(\.[0-9]*)?)\Z")
_KEYWORDS = {"node", "edge", "graph", "digraph", "subgraph", "strict"}
_LATEX_SPECIAL = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}

Model = Tuple[
    str,
    List[Tuple[str, str, bool]],
    List[Tuple[str, str, List[str]]],
]


def _quote(text: str) -> str:
    """Quote ``text`` as a DOT identifier when it is not a plain one."""
    if (_PLAIN_ID.match(text) and text.lower() not in _KEYWORDS) or (
        _NUMBER.match(text)
    ):
        return text
    return '"%s"' % text.replace("\\", "\\\\").replace('"', '\\"')


def _state_label(state: Any) -> str:
    """Readable and deterministic label of a state (sets are sorted)."""
    if isinstance(state, frozenset):
        return "{" + ", ".join(
            _state_label(item) for item in sorted_states(state)
        ) + "}"
    if isinstance(state, tuple):
        return "(" + ", ".join(_state_label(item) for item in state) + ")"
    return str(state)


def _latex_escape(text: str) -> str:
    """Escape the characters that LaTeX treats specially."""
    return "".join(_LATEX_SPECIAL.get(char, char) for char in text)


def _tikz_label(label: str) -> str:
    """Label of an edge or a node in TikZ."""
    if label == EPSILON:
        return r"$\varepsilon$"
    return _latex_escape(label)


class VisualisationMixin:
    """Text and image exports of an automaton (items 40, 41).

    ``dot`` and ``tikz`` are pure Python. ``graph``, ``svg``, ``png`` and
    ``pdf`` need the ``graphviz`` package and the Graphviz ``dot`` program.
    Depends on ``GraphMixin`` (labelled edges and final states).
    """

    __slots__ = ()

    def _dot_model(self) -> Model:
        """Describe the drawing once, for every output format.

        Returns the id of the initial node, the nodes (id, label, is_final)
        and the edges (source id, target id, symbols), with the symbols of
        parallel edges merged. Ids are s0, s1, ... in the order of
        ``sorted_states``; the empty symbol is shown as epsilon.
        """
        states = sorted_states(self.states)
        position = {state: number for number, state in enumerate(states)}
        ident = {state: "s%d" % number for state, number in position.items()}
        finals = self._final_states()
        nodes = [
            (ident[state], _state_label(state), state in finals)
            for state in states
        ]
        grouped = {}
        for source, target, symbol in self._labelled_edges():
            label = EPSILON if symbol == "" else str(symbol)
            grouped.setdefault((source, target), set()).add(label)
        ordered = sorted(
            grouped, key=lambda pair: (position[pair[0]], position[pair[1]])
        )
        edges = [
            (ident[source], ident[target], sorted(grouped[(source, target)]))
            for source, target in ordered
        ]
        return ident[self.initial_state], nodes, edges

    def dot(self) -> str:
        """Return the Graphviz DOT source of the automaton (item 40).

        Pure text: neither the ``graphviz`` package nor the ``dot``
        program is needed. Final states are double circles, and an
        invisible node draws the arrow of the initial state.

        Parameters
        ----------
        None

        Returns
        -------
        str
            The DOT source, one statement per line, ending with a newline.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|)

        References
        ----------
        Graphviz. The DOT language.
        """
        start, nodes, edges = self._dot_model()
        lines = [
            "digraph {",
            "\trankdir=LR",
            "\t__start__ [shape=point style=invis]",
            "\t__start__ -> %s" % start,
        ]
        for node_id, label, final in nodes:
            shape = "doublecircle" if final else "circle"
            lines.append(
                "\t%s [label=%s shape=%s]" % (node_id, _quote(label), shape)
            )
        for source, target, labels in edges:
            lines.append(
                "\t%s -> %s [label=%s]"
                % (source, target, _quote(",".join(labels)))
            )
        lines.append("}")
        return "\n".join(lines) + "\n"

    def graph(self):
        """Return the automaton as a ``graphviz.Digraph``.

        Parameters
        ----------
        None

        Returns
        -------
        graphviz.Digraph
            The same drawing as ``dot``.

        Raises
        ------
        ImportError
            If the ``graphviz`` package is not installed.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|)

        References
        ----------
        Graphviz. The DOT language.
        """
        try:
            import graphviz
        except ImportError as error:
            raise ImportError(
                "graph() needs the graphviz package: "
                "python -m pip install graphviz"
            ) from error
        start, nodes, edges = self._dot_model()
        digraph = graphviz.Digraph()
        digraph.attr(rankdir="LR")
        digraph.node("__start__", shape="point", style="invis")
        digraph.edge("__start__", start)
        for node_id, label, final in nodes:
            shape = "doublecircle" if final else "circle"
            digraph.node(node_id, label=label, shape=shape)
        for source, target, labels in edges:
            digraph.edge(source, target, label=",".join(labels))
        return digraph

    def _render(self, file_format: str, filename: Optional[str]) -> bytes:
        """Render with Graphviz; also write the result to ``filename``."""
        content = self.graph().pipe(format=file_format)
        if filename is not None:
            with open(filename, "wb") as handle:
                handle.write(content)
        return content

    def svg(self, filename: Optional[str] = None) -> str:
        """Return the drawing as SVG text (item 41).

        Parameters
        ----------
        filename : str, optional
            If given, the SVG is also written to this file.

        Returns
        -------
        str
            The SVG document.

        Raises
        ------
        ImportError
            If the ``graphviz`` package is not installed.

        Complexity
        ----------
        Time of the Graphviz layout.

        References
        ----------
        Graphviz. Output formats.
        """
        return self._render("svg", filename).decode("utf-8")

    def png(self, filename: Optional[str] = None) -> bytes:
        """Return the drawing as PNG bytes (item 41).

        Parameters
        ----------
        filename : str, optional
            If given, the image is also written to this file.

        Returns
        -------
        bytes
            The PNG image.

        Raises
        ------
        ImportError
            If the ``graphviz`` package is not installed.

        Complexity
        ----------
        Time of the Graphviz layout.

        References
        ----------
        Graphviz. Output formats.
        """
        return self._render("png", filename)

    def pdf(self, filename: Optional[str] = None) -> bytes:
        """Return the drawing as PDF bytes (item 41).

        Parameters
        ----------
        filename : str, optional
            If given, the document is also written to this file.

        Returns
        -------
        bytes
            The PDF document.

        Raises
        ------
        ImportError
            If the ``graphviz`` package is not installed.

        Complexity
        ----------
        Time of the Graphviz layout.

        References
        ----------
        Graphviz. Output formats.
        """
        return self._render("pdf", filename)

    def tikz(self) -> str:
        """Return a TikZ picture of the automaton (item 41).

        Pure Python, no Graphviz needed. The states are laid out on a grid
        (initial state first); loops go above the state and the two
        edges of a 2-cycle are bent. The code needs
        the TikZ library ``automata`` (loaded with usetikzlibrary).

        Parameters
        ----------
        None

        Returns
        -------
        str
            A ``tikzpicture`` environment.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|)

        References
        ----------
        Tantau. The TikZ and PGF manual (automata library).
        """
        start, nodes, edges = self._dot_model()
        by_id = {node_id: (label, final) for node_id, label, final in nodes}
        order = [start] + [
            node_id for node_id, _label, _final in nodes if node_id != start
        ]
        columns = max(1, math.ceil(math.sqrt(len(order))))
        lines = [
            r"\begin{tikzpicture}"
            "[->,>=stealth,shorten >=1pt,auto,node distance=3cm,semithick]"
        ]
        for number, node_id in enumerate(order):
            label, final = by_id[node_id]
            options = ["state"]
            if node_id == start:
                options.append("initial")
            if final:
                options.append("accepting")
            lines.append(
                "  \\node[%s] (%s) at (%d,%d) {%s};"
                % (
                    ",".join(options),
                    node_id,
                    3 * (number % columns),
                    -3 * (number // columns),
                    _latex_escape(label),
                )
            )
        pairs = {(source, target) for source, target, _labels in edges}
        chunks = []
        for source, group in itertools.groupby(edges, key=lambda e: e[0]):
            parts = ["(%s)" % source]
            for _source, target, labels in group:
                text = ",".join(_tikz_label(label) for label in labels)
                if source == target:
                    parts.append("edge [loop above] node {%s} ()" % text)
                elif (target, source) in pairs:
                    parts.append(
                        "edge [bend left] node {%s} (%s)" % (text, target)
                    )
                else:
                    parts.append("edge node {%s} (%s)" % (text, target))
            chunks.append("\n        ".join(parts))
        if chunks:
            lines.append("  \\path " + "\n        ".join(chunks) + ";")
        lines.append(r"\end{tikzpicture}")
        return "\n".join(lines)

    def latex(self) -> str:
        """Return a standalone LaTeX document with the TikZ picture.

        Parameters
        ----------
        None

        Returns
        -------
        str
            A document using the ``standalone`` class.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E|)

        References
        ----------
        Tantau. The TikZ and PGF manual (automata library).
        """
        return "\n".join([
            r"\documentclass[tikz,border=5pt]{standalone}",
            r"\usetikzlibrary{automata}",
            r"\begin{document}",
            self.tikz(),
            r"\end{document}",
            "",
        ])
