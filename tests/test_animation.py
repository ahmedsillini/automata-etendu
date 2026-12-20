"""Lot 8: HTML animation of the reading of a word."""

import json
import math
import re

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from dfa_samples import a_star_partial


def data_of(page):
    match = re.search(r"var DATA = (.*);\n", page)
    return json.loads(match.group(1))


def test_animate_documentation_example(d):
    assert len(d.animate("aab")) > 0


def test_the_page_is_a_complete_html_document(d):
    page = d.animate("aab")
    assert page.startswith("<!DOCTYPE html>")
    assert page.rstrip().endswith("</html>")
    assert "<svg" in page and "</svg>" in page
    assert "<script>" in page and "</script>" in page
    assert "<title>Reading: aab</title>" in page
    assert page.count('class="node') == 3
    assert page.count('class="edge"') == 6
    assert 'id="node-s0"' in page and 'id="node-s2"' in page
    assert 'id="edge-s0-s0"' in page and 'id="edge-s0-s1"' in page
    for number in range(3):
        assert 'id="letter-%d"' % number in page
    for name in ("btn-reset", "btn-back", "btn-next", "btn-play"):
        assert 'id="%s"' % name in page


def test_the_data_of_a_rejected_word(d):
    assert data_of(d.animate("aab")) == {
        "word": ["a", "a", "b"],
        "start": "s0",
        "finals": ["s0"],
        "steps": [
            {"from": "s0", "to": "s1", "symbol": "a"},
            {"from": "s1", "to": "s2", "symbol": "a"},
            {"from": "s2", "to": "s2", "symbol": "b"},
        ],
        "stuck": False,
        "accepted": False,
    }


def test_the_data_of_an_accepted_word(d):
    data = data_of(d.animate("aaa"))
    assert data["accepted"] is True
    assert data["stuck"] is False
    assert [step["to"] for step in data["steps"]] == ["s1", "s2", "s0"]


def test_the_empty_word(d):
    page = d.animate("")
    data = data_of(page)
    assert data["steps"] == [] and data["word"] == []
    assert data["accepted"] is True
    assert "(empty word)" in page
    assert "<title>Reading the empty word</title>" in page


def test_a_partial_automaton_gets_stuck():
    data = data_of(a_star_partial().animate("aab"))
    assert data["stuck"] is True
    assert data["accepted"] is False
    assert len(data["steps"]) == 2
    assert data["word"] == ["a", "a", "b"]


def test_an_unknown_symbol_is_refused(d):
    with pytest.raises(ValueError):
        d.animate("abc")


def test_the_page_uses_no_external_resource(d):
    page = d.animate("aab")
    clean = page.replace("http://www.w3.org/2000/svg", "")
    assert "http" not in clean
    assert "<link" not in clean
    assert "src=" not in clean
    assert "@@" not in page


def test_labels_and_symbols_are_escaped():
    automaton = ExtendedDFA(
        states={"<x>"},
        input_symbols={"&"},
        transitions={"<x>": {"&": "<x>"}},
        initial_state="<x>",
        final_states={"<x>"},
    )
    page = automaton.animate("&&")
    assert "&lt;x&gt;" in page
    assert "&amp;" in page
    assert "<x>" not in page
    assert data_of(page)["word"] == ["&", "&"]


def test_a_single_state_automaton():
    automaton = ExtendedDFA(
        states={"s"},
        input_symbols={"a"},
        transitions={"s": {"a": "s"}},
        initial_state="s",
        final_states={"s"},
    )
    page = automaton.animate("aa")
    assert page.count('class="node') == 1
    assert 'id="edge-s0-s0"' in page


def test_the_automaton_is_not_modified(d):
    states, transitions = d.states, d.transitions
    d.animate("aab")
    assert d.states == states
    assert d.transitions == transitions


def test_animate_is_a_dfa_method():
    assert not hasattr(ExtendedNFA, "animate")


def loop_direction(page, state_id):
    """Direction of the loop of a node, in degrees (the y axis points down)."""
    found = re.search(
        r'id="edge-%s-%s" class="edge"><path d="([^"]*)"' % (state_id, state_id),
        page,
    )
    numbers = [float(v) for v in re.findall(r"-?[0-9]+[.]?[0-9]*", found.group(1))]
    _fx, _fy, before_x, before_y, after_x, after_y, _lx, _ly = numbers
    circle = re.search(
        r'id="node-%s" class="node[^"]*"><circle cx="([0-9]+)" cy="([0-9]+)"'
        % state_id,
        page,
    )
    center_x, center_y = float(circle.group(1)), float(circle.group(2))
    return math.degrees(
        math.atan2(
            (before_y + after_y) / 2 - center_y,
            (before_x + after_x) / 2 - center_x,
        )
    ) % 360


def angle_gap(first, second):
    difference = abs(first - second) % 360
    return min(difference, 360 - difference)


def test_loops_point_away_from_the_other_edges(d):
    page = d.animate("aab")
    assert angle_gap(loop_direction(page, "s0"), 270) < 15
    assert angle_gap(loop_direction(page, "s1"), 270) < 15
    last = loop_direction(page, "s2")
    assert angle_gap(last, 270) >= 50
    assert angle_gap(last, 319) >= 50
