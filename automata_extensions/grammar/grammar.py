"""Grammars and derivation sequences (items 55 and 56)."""

from collections import deque
from typing import (
    Any,
    Dict,
    Iterable,
    List,
    Mapping,
    Optional,
    Sequence,
    Tuple,
)

from ..utils.ordering import sorted_states
from ..utils.regex_text import EMPTY_SET

ARROWS = ("->", "\u2192")
EPSILON = "\u03b5"
EPSILON_WORDS = ("", "eps", EPSILON)

Rhs = Tuple[str, ...]
Rule = Tuple[str, Rhs]


class Grammar:
    """An immutable grammar: variables, terminals, productions, start.

    A production is a pair (variable, right-hand side); a right-hand side
    is a tuple of symbols, and the empty tuple is the empty word. The
    variables are the keys of ``productions``. Conversions and derivations
    are available for right-linear (regular) grammars: every right-hand
    side is a string of terminals, optionally followed by one variable.

    Attributes
    ----------
    variables : frozenset
        The non-terminal symbols.
    terminals : frozenset
        The terminal symbols.
    start : str
        The start variable.
    productions : dict
        Each variable mapped to the tuple of its right-hand sides (treat
        it as read-only).
    """

    __slots__ = ("variables", "terminals", "start", "productions", "_spaced")

    def __init__(
        self,
        productions: Mapping[str, Iterable[Iterable[str]]],
        start: str,
        terminals: Optional[Iterable[str]] = None,
    ) -> None:
        """Build a grammar.

        Parameters
        ----------
        productions : Mapping
            Each variable mapped to its alternatives (each one an iterable
            of symbols; an empty one is the empty word). A variable
            without alternative is allowed.
        start : str
            The start variable; it must be a key of ``productions``.
        terminals : Iterable[str], optional
            The terminals. Default: the symbols of the right-hand sides
            that are not variables.

        Raises
        ------
        ValueError
            If the start variable is not a key, if a terminal is also a
            variable, or if a right-hand side uses an unknown symbol.

        Complexity
        ----------
        O(size of the grammar)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        table = {
            variable: tuple(tuple(rhs) for rhs in alternatives)
            for variable, alternatives in productions.items()
        }
        variables = frozenset(table)
        if start not in variables:
            raise ValueError(
                "the start symbol %r is not a variable" % (start,)
            )
        used = {
            symbol
            for alternatives in table.values()
            for rhs in alternatives
            for symbol in rhs
        }
        if terminals is None:
            known = frozenset(used - variables)
        else:
            known = frozenset(terminals)
            if known & variables:
                raise ValueError("terminals and variables must be disjoint")
            unknown = used - variables - known
            if unknown:
                raise ValueError(
                    "unknown symbols: %r" % (sorted(map(repr, unknown)),)
                )
        object.__setattr__(self, "variables", variables)
        object.__setattr__(self, "terminals", known)
        object.__setattr__(self, "start", start)
        object.__setattr__(self, "productions", table)
        object.__setattr__(
            self,
            "_spaced",
            any(len(symbol) > 1 for symbol in variables | known),
        )

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("a Grammar is immutable")

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Grammar):
            return NotImplemented
        return (
            self.variables == other.variables
            and self.terminals == other.terminals
            and self.start == other.start
            and self.productions == other.productions
        )

    def __hash__(self) -> int:
        return hash((
            self.variables,
            self.terminals,
            self.start,
            tuple(
                (variable, self.productions[variable])
                for variable in sorted_states(self.variables)
            ),
        ))

    def text_of(self, symbols: Sequence[str]) -> str:
        """Return symbols as text (epsilon for none).

        Symbols are written side by side, or separated by spaces when some
        symbol of the grammar has more than one character.

        Parameters
        ----------
        symbols : Sequence[str]
            A right-hand side or a sentential form.

        Returns
        -------
        str
            The text.

        Complexity
        ----------
        O(|symbols|)

        References
        ----------
        None.
        """
        if not symbols:
            return EPSILON
        return (" " if self._spaced else "").join(symbols)

    def __str__(self) -> str:
        order = [self.start] + [
            variable
            for variable in sorted_states(self.variables)
            if variable != self.start
        ]
        lines = []
        for variable in order:
            alternatives = self.productions[variable]
            if alternatives:
                body = " | ".join(self.text_of(rhs) for rhs in alternatives)
            else:
                body = EMPTY_SET
            lines.append("%s -> %s" % (variable, body))
        return "\n".join(lines)

    def __repr__(self) -> str:
        return "Grammar(start=%r, productions=%r)" % (
            self.start,
            self.productions,
        )

    def linear_parts(self, rhs: Rhs) -> Optional[Tuple[Rhs, Optional[str]]]:
        """Split a right-hand side into its terminals and its final variable.

        Parameters
        ----------
        rhs : tuple
            A right-hand side.

        Returns
        -------
        tuple or None
            (terminals, variable or None) if ``rhs`` is a string of
            terminals optionally followed by one variable, else None.

        Complexity
        ----------
        O(|rhs|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        if rhs and rhs[-1] in self.variables:
            head, tail = rhs[:-1], rhs[-1]
        else:
            head, tail = rhs, None
        if any(symbol in self.variables for symbol in head):
            return None
        return head, tail

    def is_right_linear(self) -> bool:
        """Tell whether every production is right-linear (A -> wB or A -> w).

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True for a regular (right-linear) grammar.

        Complexity
        ----------
        O(size of the grammar)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return all(
            self.linear_parts(rhs) is not None
            for alternatives in self.productions.values()
            for rhs in alternatives
        )

    def _search(self, word: Iterable[str]) -> Optional[List[Rule]]:
        """Shortest derivation of ``word`` by breadth-first search.

        The search states are pairs (variable, number of symbols read).
        """
        if not self.is_right_linear():
            raise ValueError(
                "derivations are only built for right-linear grammars"
            )
        symbols = tuple(word)
        origin = (self.start, 0)
        parent: Dict[Tuple[str, int], Optional[Tuple[Any, Rule]]] = {
            origin: None
        }
        queue = deque([origin])
        while queue:
            state = queue.popleft()
            variable, index = state
            for rhs in self.productions[variable]:
                head, tail = self.linear_parts(rhs)
                end = index + len(head)
                if symbols[index:end] != head:
                    continue
                rule = (variable, rhs)
                if tail is None:
                    if end == len(symbols):
                        return self._path(parent, state) + [rule]
                    continue
                following = (tail, end)
                if following not in parent:
                    parent[following] = (state, rule)
                    queue.append(following)
        return None

    @staticmethod
    def _path(parent, state) -> List[Rule]:
        """Rules leading from the start state to ``state``."""
        rules: List[Rule] = []
        while parent[state] is not None:
            previous, rule = parent[state]
            rules.append(rule)
            state = previous
        rules.reverse()
        return rules

    def generates(self, word: Iterable[str]) -> bool:
        """Tell whether the grammar generates ``word``.

        Parameters
        ----------
        word : Iterable[str]
            A string of one-character symbols, or a sequence of symbols.

        Returns
        -------
        bool
            True if some derivation produces the word.

        Raises
        ------
        ValueError
            If the grammar is not right-linear.

        Complexity
        ----------
        O(number of productions * (|word| + 1))

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self._search(word) is not None

    def derive(self, word: Iterable[str]) -> "DerivationStep":
        """Return a shortest derivation of ``word``.

        Every step rewrites the only variable of the sentential form (the
        derivation tree of a right-linear grammar is a chain). Among the
        derivations of the same length the first one met in the order of
        the productions is chosen.

        Parameters
        ----------
        word : Iterable[str]
            A string of one-character symbols, or a sequence of symbols.

        Returns
        -------
        DerivationStep
            The last step; ``previous`` links lead back to the start.

        Raises
        ------
        ValueError
            If the word is not generated, or the grammar is not
            right-linear.

        Complexity
        ----------
        O(number of productions * (|word| + 1))

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        rules = self._search(word)
        if rules is None:
            raise ValueError("the word is not generated by the grammar")
        step = DerivationStep(self, (self.start,))
        prefix: Tuple[str, ...] = ()
        for variable, rhs in rules:
            form = prefix + rhs
            step = DerivationStep(self, form, (variable, rhs), step)
            prefix = tuple(s for s in form if s in self.terminals)
        return step

    @classmethod
    def from_string(cls, text: str, start: Optional[str] = None) -> "Grammar":
        """Parse a grammar written one production line per variable.

        A line reads ``A -> alternative | alternative``; the arrow is "->"
        or the arrow character U+2192. The left-hand sides are the
        variables, every other symbol is a terminal. An alternative is
        read character by character, or word by word when it contains
        spaces. The empty alternative, "eps" and the epsilon character
        mean the empty word, and the empty-set character means no
        alternative. Blank lines and lines starting with "#" are ignored;
        a variable written on several lines gets all its alternatives.

        Parameters
        ----------
        text : str
            The grammar.
        start : str, optional
            The start variable. Default: the variable of the first line.

        Returns
        -------
        Grammar
            The grammar.

        Raises
        ------
        ValueError
            If a line has no arrow or a bad left-hand side, or if the text
            has no production.

        Complexity
        ----------
        O(|text|)

        References
        ----------
        None.
        """
        table: Dict[str, List[Rhs]] = {}
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            for arrow in ARROWS:
                if arrow in line:
                    head, _, body = line.partition(arrow)
                    break
            else:
                raise ValueError("no arrow in the line %r" % raw)
            variable = head.strip()
            if not variable or any(char.isspace() for char in variable):
                raise ValueError("bad left-hand side in the line %r" % raw)
            alternatives = table.setdefault(variable, [])
            for part in body.split("|"):
                alternative = part.strip()
                if alternative == EMPTY_SET:
                    continue
                if alternative in EPSILON_WORDS:
                    rhs: Rhs = ()
                elif any(char.isspace() for char in alternative):
                    rhs = tuple(alternative.split())
                else:
                    rhs = tuple(alternative)
                if rhs not in alternatives:
                    alternatives.append(rhs)
        if not table:
            raise ValueError("the text contains no production")
        first = next(iter(table))
        return cls(table, first if start is None else start)


class DerivationStep:
    """One step of a derivation: a sentential form and the rule applied.

    The first step holds the start variable and no rule. ``previous``
    links each step to the one before it.

    Attributes
    ----------
    grammar : Grammar
        The grammar of the derivation.
    form : tuple
        The sentential form after this step.
    rule : tuple or None
        The (variable, right-hand side) applied at this step.
    previous : DerivationStep or None
        The step before, None for the first one.
    """

    __slots__ = ("grammar", "form", "rule", "previous")

    def __init__(
        self,
        grammar: Grammar,
        form: Tuple[str, ...],
        rule: Optional[Rule] = None,
        previous: Optional["DerivationStep"] = None,
    ) -> None:
        self.grammar = grammar
        self.form = form
        self.rule = rule
        self.previous = previous

    def steps(self) -> List["DerivationStep"]:
        """Return the steps from the first one to this one.

        Parameters
        ----------
        None

        Returns
        -------
        list
            The chain of steps.

        Complexity
        ----------
        O(number of steps)

        References
        ----------
        None.
        """
        chain = []
        step: Optional[DerivationStep] = self
        while step is not None:
            chain.append(step)
            step = step.previous
        chain.reverse()
        return chain

    def rules(self) -> List[Rule]:
        """Return the rules applied, in order.

        Parameters
        ----------
        None

        Returns
        -------
        list
            The (variable, right-hand side) pairs.

        Complexity
        ----------
        O(number of steps)

        References
        ----------
        None.
        """
        return [step.rule for step in self.steps() if step.rule is not None]

    def word(self) -> str:
        """Return the word derived so far: the terminals of the form.

        Parameters
        ----------
        None

        Returns
        -------
        str
            The terminals of the sentential form, side by side.

        Complexity
        ----------
        O(|form|)

        References
        ----------
        None.
        """
        return "".join(
            symbol for symbol in self.form if symbol in self.grammar.terminals
        )

    def is_complete(self) -> bool:
        """Tell whether the form contains terminals only.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True when the derivation is finished.

        Complexity
        ----------
        O(|form|)

        References
        ----------
        None.
        """
        return all(symbol in self.grammar.terminals for symbol in self.form)

    def text(self) -> str:
        """Return the sentential form as text (epsilon for the empty form).

        Parameters
        ----------
        None

        Returns
        -------
        str
            The form.

        Complexity
        ----------
        O(|form|)

        References
        ----------
        None.
        """
        return self.grammar.text_of(self.form)

    def sequence(self) -> str:
        """Return the sentential forms of the derivation joined by arrows.

        Parameters
        ----------
        None

        Returns
        -------
        str
            For example "S => aS => aab" (with double arrows).

        Complexity
        ----------
        O(number of steps * |form|)

        References
        ----------
        None.
        """
        return " => ".join(step.text() for step in self.steps())

    def __str__(self) -> str:
        return self.sequence()

    def __repr__(self) -> str:
        return "DerivationStep(%r)" % self.sequence()
