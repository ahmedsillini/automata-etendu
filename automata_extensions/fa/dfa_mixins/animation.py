"""Module animation: defines AnimationMixin."""

import html
import json
import math
from typing import Any, Dict, Iterable, List, Tuple

from ...utils.ordering import sorted_states

RADIUS = 28
GAP_X = 150
GAP_Y = 130
MARGIN = 90
LOOP_REACH = 60
LOOP_SPREAD = 0.45
CLEARANCE = math.radians(55)
# Loop directions in degrees, from the top (270, the y axis points down).
PREFERENCE = [270, 300, 240, 330, 210, 0, 180, 30, 150, 60, 120, 90]

CSS = """
body { font-family: sans-serif; margin: 20px; }
h1 { font-size: 20px; }
#word { margin: 10px 0; }
.letter { display: inline-block; min-width: 18px; padding: 2px 6px;
  margin: 2px; border: 1px solid #adb5bd; border-radius: 4px;
  font: 20px monospace; text-align: center; }
.letter.read { background: #d3f9d8; }
.letter.next { background: #ffe08a; }
button { font-size: 16px; margin-right: 6px; padding: 4px 12px; }
#status { font-size: 16px; min-height: 24px; }
svg { border: 1px solid #dee2e6; max-width: 100%; height: auto; }
.node circle { fill: #ffffff; stroke: #343a40; stroke-width: 2; }
.node .inner { fill: none; }
.node.current circle { fill: #ffe08a; }
.node text, .edge text { font: 16px sans-serif; text-anchor: middle;
  dominant-baseline: middle; fill: #212529; }
.edge path { fill: none; stroke: #6c757d; stroke-width: 2; }
.edge.active path { stroke: #d9480f; stroke-width: 4; }
.edge.active text { fill: #d9480f; font-weight: bold; }
.start { stroke: #6c757d; stroke-width: 2; }
"""

SCRIPT = """
var DATA = @@DATA@@;
var position = 0;
var timer = null;

function stateAt(index) {
  if (index === 0) {
    return DATA.start;
  }
  return DATA.steps[index - 1].to;
}

function mark(element, name, on) {
  if (on) {
    element.classList.add(name);
  } else {
    element.classList.remove(name);
  }
}

function render() {
  var nodes = document.querySelectorAll('.node');
  var current = 'node-' + stateAt(position);
  for (var i = 0; i < nodes.length; i++) {
    mark(nodes[i], 'current', nodes[i].id === current);
  }
  var used = null;
  if (position > 0) {
    var step = DATA.steps[position - 1];
    used = 'edge-' + step.from + '-' + step.to;
  }
  var edges = document.querySelectorAll('.edge');
  for (var j = 0; j < edges.length; j++) {
    var active = edges[j].id === used;
    mark(edges[j], 'active', active);
    var arrow = active ? 'url(#arrow-active)' : 'url(#arrow)';
    edges[j].querySelector('path').setAttribute('marker-end', arrow);
  }
  for (var k = 0; k < DATA.word.length; k++) {
    var letter = document.getElementById('letter-' + k);
    mark(letter, 'read', k < position);
    mark(letter, 'next', k === position);
  }
  var box = document.getElementById('status');
  if (position < DATA.steps.length) {
    box.textContent = 'Step ' + position + ' of ' + DATA.word.length +
      ': next symbol ' + DATA.word[position];
  } else if (DATA.stuck) {
    box.textContent = 'Rejected: no transition on the symbol ' +
      DATA.word[position];
  } else if (DATA.accepted) {
    box.textContent = 'Accepted: the word is read and the state is final';
  } else {
    box.textContent = 'Rejected: the word is read but the state is not final';
  }
}

function stop() {
  if (timer !== null) {
    clearInterval(timer);
    timer = null;
  }
  document.getElementById('btn-play').textContent = 'Play';
}

function forward() {
  if (position < DATA.steps.length) {
    position += 1;
    render();
  } else {
    stop();
  }
}

function backward() {
  if (position > 0) {
    position -= 1;
    render();
  }
}

function restart() {
  stop();
  position = 0;
  render();
}

function play() {
  if (timer !== null) {
    stop();
    return;
  }
  if (position === DATA.steps.length) {
    position = 0;
    render();
  }
  timer = setInterval(forward, 900);
  document.getElementById('btn-play').textContent = 'Pause';
}

document.getElementById('btn-reset').onclick = restart;
document.getElementById('btn-back').onclick = backward;
document.getElementById('btn-next').onclick = forward;
document.getElementById('btn-play').onclick = play;
render();
"""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>@@TITLE@@</title>
<style>@@CSS@@</style>
</head>
<body>
<h1>@@TITLE@@</h1>
<div id="word">@@LETTERS@@</div>
<div id="controls">
<button id="btn-reset">Reset</button>
<button id="btn-back">Back</button>
<button id="btn-next">Step</button>
<button id="btn-play">Play</button>
</div>
<p id="status"></p>
@@SVG@@
<script>@@SCRIPT@@</script>
</body>
</html>
"""

DEFS = (
    "<defs>"
    '<marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4"'
    ' orient="auto" markerUnits="userSpaceOnUse">'
    '<path d="M 0 0 L 10 4 L 0 8 z" fill="#6c757d"/></marker>'
    '<marker id="arrow-active" markerWidth="10" markerHeight="8" refX="9"'
    ' refY="4" orient="auto" markerUnits="userSpaceOnUse">'
    '<path d="M 0 0 L 10 4 L 0 8 z" fill="#d9480f"/></marker>'
    "</defs>"
)


def _on_circle(
    center_x: float, center_y: float, target_x: float, target_y: float
) -> Tuple[float, float]:
    """Point of the circle around a node that faces ``target``."""
    distance = math.hypot(target_x - center_x, target_y - center_y)
    return (
        center_x + RADIUS * (target_x - center_x) / distance,
        center_y + RADIUS * (target_y - center_y) / distance,
    )


def _angle(
    from_x: float, from_y: float, to_x: float, to_y: float
) -> float:
    """Direction of a vector, in radians (the y axis points down)."""
    return math.atan2(to_y - from_y, to_x - from_x)


def _gap(first: float, second: float) -> float:
    """Smallest angle between two directions, in radians."""
    difference = abs(first - second) % (2 * math.pi)
    return min(difference, 2 * math.pi - difference)


def _control(
    source: str,
    target: str,
    place: Dict[str, Tuple[int, int]],
    curved: bool,
) -> Tuple[float, float, float, float]:
    """Control point of an edge and the unit normal that bends it."""
    x1, y1 = place[source]
    x2, y2 = place[target]
    length = math.hypot(x2 - x1, y2 - y1)
    normal_x, normal_y = -(y2 - y1) / length, (x2 - x1) / length
    bend = 44 if curved else 0
    return (
        (x1 + x2) / 2.0 + normal_x * bend,
        (y1 + y2) / 2.0 + normal_y * bend,
        normal_x,
        normal_y,
    )


def _loop(x: int, y: int, theta: float) -> Tuple[str, Tuple[float, float]]:
    """SVG path of a loop that points in the direction ``theta``."""

    def point(radius: float, angle: float) -> Tuple[float, float]:
        return x + radius * math.cos(angle), y + radius * math.sin(angle)

    first = point(RADIUS, theta - 0.5)
    last = point(RADIUS, theta + 0.5)
    before = point(RADIUS + LOOP_REACH, theta - LOOP_SPREAD)
    after = point(RADIUS + LOOP_REACH, theta + LOOP_SPREAD)
    path = "M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" % (
        first + before + after + last
    )
    return path, point(RADIUS + 50, theta)


def _loop_angles(
    start: str,
    order: List[str],
    edges: List[Tuple[str, str, List[str]]],
    place: Dict[str, Tuple[int, int]],
    pairs: set,
) -> Dict[str, float]:
    """Direction of the loop of every node, away from its other edges.

    The directions are tried from the top towards the others; the first
    one that keeps at least CLEARANCE from every edge of the node (and from
    the arrow of the initial state) is used, else the clearest one.
    """
    busy: Dict[str, List[float]] = {node_id: [] for node_id in order}
    busy[start].append(math.pi)
    for source, target, _labels in edges:
        if source == target:
            continue
        control_x, control_y, _nx, _ny = _control(
            source, target, place, (target, source) in pairs
        )
        for node_id in (source, target):
            x, y = place[node_id]
            busy[node_id].append(_angle(x, y, control_x, control_y))
    angles = {}
    for node_id in order:
        best, best_gap = None, -1.0
        for degrees in PREFERENCE:
            theta = math.radians(degrees)
            clearance = min(
                (_gap(theta, other) for other in busy[node_id]),
                default=math.pi,
            )
            if clearance >= CLEARANCE:
                best = theta
                break
            if clearance > best_gap:
                best, best_gap = theta, clearance
        angles[node_id] = best
    return angles


def _edge_geometry(
    source: str,
    target: str,
    place: Dict[str, Tuple[int, int]],
    curved: bool,
    loop_angle: float = -math.pi / 2,
) -> Tuple[str, Tuple[float, float]]:
    """SVG path of an edge and position of its label."""
    x1, y1 = place[source]
    if source == target:
        return _loop(x1, y1, loop_angle)
    x2, y2 = place[target]
    control_x, control_y, normal_x, normal_y = _control(
        source, target, place, curved
    )
    start_x, start_y = _on_circle(x1, y1, control_x, control_y)
    end_x, end_y = _on_circle(x2, y2, control_x, control_y)
    path = "M %.1f %.1f Q %.1f %.1f %.1f %.1f" % (
        start_x,
        start_y,
        control_x,
        control_y,
        end_x,
        end_y,
    )
    label_x = 0.25 * start_x + 0.5 * control_x + 0.25 * end_x + normal_x * 14
    label_y = 0.25 * start_y + 0.5 * control_y + 0.25 * end_y + normal_y * 14
    return path, (label_x, label_y)


def _svg(
    start: str,
    nodes: List[Tuple[str, str, bool]],
    edges: List[Tuple[str, str, List[str]]],
) -> str:
    """Draw the automaton: nodes on a grid (initial state first)."""
    order = [start] + [
        node_id for node_id, _label, _final in nodes if node_id != start
    ]
    columns = max(1, math.ceil(math.sqrt(len(order))))
    rows = math.ceil(len(order) / columns)
    place = {
        node_id: (
            MARGIN + GAP_X * (number % columns),
            MARGIN + GAP_Y * (number // columns),
        )
        for number, node_id in enumerate(order)
    }
    width = 2 * MARGIN + GAP_X * (columns - 1)
    height = 2 * MARGIN + GAP_Y * (rows - 1)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"'
        ' viewBox="0 0 %d %d">' % (width, height, width, height),
        DEFS,
    ]
    start_x, start_y = place[start]
    parts.append(
        '<line class="start" x1="%d" y1="%d" x2="%d" y2="%d"'
        ' marker-end="url(#arrow)"/>'
        % (start_x - 62, start_y, start_x - RADIUS, start_y)
    )
    pairs = {(source, target) for source, target, _labels in edges}
    angles = _loop_angles(start, order, edges, place, pairs)
    for source, target, labels in edges:
        curved = source != target and (target, source) in pairs
        path, (label_x, label_y) = _edge_geometry(
            source, target, place, curved, angles.get(source, -math.pi / 2)
        )
        parts.append(
            '<g id="edge-%s-%s" class="edge"><path d="%s"'
            ' marker-end="url(#arrow)"/>'
            '<text x="%.1f" y="%.1f">%s</text></g>'
            % (
                source,
                target,
                path,
                label_x,
                label_y,
                html.escape(",".join(labels)),
            )
        )
    for node_id, label, final in nodes:
        x, y = place[node_id]
        parts.append(
            '<g id="node-%s" class="node%s">'
            '<circle cx="%d" cy="%d" r="%d"/>'
            % (node_id, " final" if final else "", x, y, RADIUS)
        )
        if final:
            parts.append(
                '<circle class="inner" cx="%d" cy="%d" r="%d"/>'
                % (x, y, RADIUS - 6)
            )
        parts.append(
            '<text x="%d" y="%d">%s</text></g>'
            % (x, y, html.escape(label))
        )
    parts.append("</svg>")
    return "".join(parts)


class AnimationMixin:
    """HTML animation of the reading of a word by a DFA.

    Depends on ``ExecutionMixin`` and ``VisualisationMixin``.
    """

    __slots__ = ()

    def animate(self, word: Iterable[str]) -> str:
        """Return a self-contained HTML page that animates the reading.

        The page holds the drawing of the automaton (states on a grid,
        initial state first), the word, and four buttons (reset, back,
        step, play). Each step lights up the transition that is taken and
        the new current state; at the end the page says whether the word is
        accepted or, for a partial DFA, that no transition exists. The
        page uses no external resource: save it in a file and open it in
        a browser.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of input symbols.

        Returns
        -------
        str
            The HTML document.

        Raises
        ------
        ValueError
            If a symbol of the word is not in the alphabet.

        Complexity
        ----------
        O(|Q| log |Q| + |E| log |E| + |word|)

        References
        ----------
        None.
        """
        symbols = list(word)
        trace = self.execution_trace(symbols)
        start, nodes, edges = self._dot_model()
        ids = dict(
            zip(sorted_states(self.states), (node[0] for node in nodes))
        )
        data: Dict[str, Any] = {
            "word": symbols,
            "start": start,
            "finals": [node_id for node_id, _l, final in nodes if final],
            "steps": [
                {"from": ids[source], "to": ids[target], "symbol": symbol}
                for source, symbol, target in trace
            ],
            "stuck": len(trace) < len(symbols),
            "accepted": bool(self.accepts_input(symbols)),
        }
        payload = json.dumps(data, sort_keys=True)
        payload = payload.replace("</", "<" + chr(92) + "/")
        if symbols:
            title = "Reading: " + "".join(symbols)
            letters = "".join(
                '<span id="letter-%d" class="letter">%s</span>'
                % (number, html.escape(symbol))
                for number, symbol in enumerate(symbols)
            )
        else:
            title = "Reading the empty word"
            letters = '<span class="letter">(empty word)</span>'
        return (
            PAGE.replace("@@TITLE@@", html.escape(title))
            .replace("@@CSS@@", CSS)
            .replace("@@LETTERS@@", letters)
            .replace("@@SVG@@", _svg(start, nodes, edges))
            .replace("@@SCRIPT@@", SCRIPT.replace("@@DATA@@", payload))
        )
