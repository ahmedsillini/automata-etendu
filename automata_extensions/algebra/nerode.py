"""Myhill-Nerode classes (item 59)."""

from dataclasses import dataclass
from typing import Any, FrozenSet


@dataclass(frozen=True)
class NerodeClass:
    """A class of the Myhill-Nerode equivalence of a regular language.

    Two words u and v are equivalent when u^-1 L = v^-1 L, that is when
    no suffix distinguishes them. The number of classes is the number of
    states of the minimal DFA.

    Attributes
    ----------
    word : str
        The shortest word of the class (the first one in the order
        "shorter first, then alphabetical").
    states : frozenset
        The accessible states of the automaton that the words of the
        class lead to (they are pairwise equivalent).
    accepting : bool
        True if the words of the class belong to the language.
    """

    word: str
    states: FrozenSet[Any]
    accepting: bool
