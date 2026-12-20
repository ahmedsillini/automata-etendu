"""Regular expressions: syntax tree, parser and derivatives (item 49)."""

from collections import deque
from dataclasses import dataclass
from typing import FrozenSet, Iterable, List, Optional

from ..utils.ordering import sorted_states
from ..utils.regex_text import EMPTY_SET, OTHER_RESERVED, symbol_text

try:
    from automata.base.exceptions import InvalidRegexError as _SyntaxBase
except ImportError:  # pragma: no cover
    _SyntaxBase = ValueError


class RegexSyntaxError(_SyntaxBase):
    """The text is not a valid regular expression."""


class UnsupportedRegexOperator(RegexSyntaxError):
    """The text uses an automata-lib operator that is not translated here."""


class Regex:
    """Base class of the nodes of a regular expression.

    The nodes are immutable and hashable. The syntax is the one of
    automata-lib for the operators ``|``, ``*``, ``+``, ``?`` and ``()``
    (the empty word), with the backslash as escape character.
    """

    def nullable(self) -> bool:
        """Tell whether the empty word belongs to the language.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if the language contains the empty word.

        Complexity
        ----------
        O(size of the expression)

        References
        ----------
        Brzozowski, J. A. (1964). Derivatives of regular expressions.
        """
        raise NotImplementedError

    def symbols(self) -> FrozenSet[str]:
        """Return the symbols that occur in the expression.

        Parameters
        ----------
        None

        Returns
        -------
        frozenset
            The symbols.

        Complexity
        ----------
        O(size of the expression)

        References
        ----------
        None.
        """
        raise NotImplementedError

    def simplify(self, sort: bool = True) -> "Regex":
        """Return an equivalent expression in a normal form.

        Rules: the empty set is the zero of the concatenation and the
        neutral element of the union, epsilon is the neutral element of the
        concatenation, the star of the empty set, of epsilon or of a star
        is simplified, and unions are flattened, deduplicated and sorted
        (associativity, commutativity and idempotence). This is what makes
        the number of derivatives finite. With ``sort`` False the terms of
        a union keep their order (duplicates are still removed), which
        keeps the shape of a computation readable.

        Parameters
        ----------
        sort : bool, optional
            Sort the terms of the unions. Default True.

        Returns
        -------
        Regex
            A new simplified expression.

        Complexity
        ----------
        O(n log n) for an expression of size n.

        References
        ----------
        Brzozowski, J. A. (1964). Derivatives of regular expressions.
        """
        raise NotImplementedError

    def _derive(self, symbol: str) -> "Regex":
        """Textbook derivative, without simplification."""
        raise NotImplementedError

    def _terms(self) -> List["Regex"]:
        """Terms of a union (the expression itself otherwise)."""
        return [self]

    def derivative(self, symbol: str, simplify: bool = True) -> "Regex":
        """Return the Brzozowski derivative with respect to ``symbol``.

        The derivative of a language L is {w : symbol.w is in L}. It is
        computed by recursion on the expression: the derivative of a
        concatenation x.y is d(x).y, plus d(y) when x is nullable, and the
        derivative of a star x* is d(x).x*.

        Parameters
        ----------
        symbol : str
            The symbol.
        simplify : bool, optional
            Simplify the result. Default True; False gives the textbook
            expression.

        Returns
        -------
        Regex
            A new expression; ``self`` is not modified.

        Complexity
        ----------
        O(size of the expression)

        References
        ----------
        Brzozowski, J. A. (1964). Derivatives of regular expressions.
        """
        result = self._derive(symbol)
        return result.simplify() if simplify else result

    def derivative_word(self, word: Iterable[str]) -> "Regex":
        """Return the derivative with respect to a word.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of symbols.

        Returns
        -------
        Regex
            The simplified derivative (``self`` for the empty word).

        Complexity
        ----------
        O(|word| * size of the expression)

        References
        ----------
        Brzozowski, J. A. (1964). Derivatives of regular expressions.
        """
        result = self
        for symbol in word:
            result = result.derivative(symbol)
        return result

    def matches(self, word: Iterable[str]) -> bool:
        """Tell whether the language contains ``word``.

        The word is recognised iff its derivative is nullable.

        Parameters
        ----------
        word : Iterable[str]
            The word, as a string or a sequence of symbols.

        Returns
        -------
        bool
            True if the word belongs to the language.

        Complexity
        ----------
        O(|word| * size of the expression)

        References
        ----------
        Brzozowski, J. A. (1964). Derivatives of regular expressions.
        """
        return self.derivative_word(word).nullable()

    def to_dfa(self, input_symbols: Optional[Iterable[str]] = None):
        """Return the complete DFA whose states are the derivatives.

        The initial state is the simplified expression and each state has
        one transition per symbol, to its derivative. A state is final iff
        it is nullable. The number of states is finite thanks to the
        normal form of ``simplify``.

        Parameters
        ----------
        input_symbols : Iterable[str], optional
            The alphabet. Default: the symbols of the expression.

        Returns
        -------
        ExtendedDFA
            A new complete DFA whose states are ``Regex`` objects.

        Complexity
        ----------
        O(number of derivatives * |Sigma| * size of the expression)

        References
        ----------
        Brzozowski, J. A. (1964). Derivatives of regular expressions.
        """
        from ..fa.dfa import ExtendedDFA

        if input_symbols is None:
            alphabet = self.symbols()
        else:
            alphabet = frozenset(input_symbols)
        symbols = sorted_states(alphabet)
        initial = self.simplify()
        states = {initial}
        transitions = {}
        queue = deque([initial])
        while queue:
            current = queue.popleft()
            row = {}
            for symbol in symbols:
                target = current.derivative(symbol)
                if target not in states:
                    states.add(target)
                    queue.append(target)
                row[symbol] = target
            transitions[current] = row
        return ExtendedDFA(
            states=states,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=initial,
            final_states={state for state in states if state.nullable()},
        )


@dataclass(frozen=True)
class Empty(Regex):
    """The empty language."""

    def nullable(self) -> bool:
        return False

    def symbols(self) -> FrozenSet[str]:
        return frozenset()

    def simplify(self, sort: bool = True) -> Regex:
        return self

    def _derive(self, symbol: str) -> Regex:
        return Empty()

    def __str__(self) -> str:
        return EMPTY_SET


@dataclass(frozen=True)
class Epsilon(Regex):
    """The language that contains only the empty word."""

    def nullable(self) -> bool:
        return True

    def symbols(self) -> FrozenSet[str]:
        return frozenset()

    def simplify(self, sort: bool = True) -> Regex:
        return self

    def _derive(self, symbol: str) -> Regex:
        return Empty()

    def __str__(self) -> str:
        return "()"


@dataclass(frozen=True)
class Symbol(Regex):
    """The language that contains one symbol."""

    char: str

    def nullable(self) -> bool:
        return False

    def symbols(self) -> FrozenSet[str]:
        return frozenset({self.char})

    def simplify(self, sort: bool = True) -> Regex:
        return self

    def _derive(self, symbol: str) -> Regex:
        return Epsilon() if symbol == self.char else Empty()

    def __str__(self) -> str:
        return symbol_text(self.char)


@dataclass(frozen=True)
class Union(Regex):
    """The union of two languages."""

    left: Regex
    right: Regex

    def nullable(self) -> bool:
        return self.left.nullable() or self.right.nullable()

    def symbols(self) -> FrozenSet[str]:
        return self.left.symbols() | self.right.symbols()

    def _terms(self) -> List[Regex]:
        return self.left._terms() + self.right._terms()

    def simplify(self, sort: bool = True) -> Regex:
        parts = {}
        for term in self._terms():
            for part in term.simplify(sort)._terms():
                if not isinstance(part, Empty):
                    parts[part] = None
        ordered = sorted(parts, key=str) if sort else list(parts)
        if not ordered:
            return Empty()
        result = ordered[0]
        for term in ordered[1:]:
            result = Union(result, term)
        return result

    def _derive(self, symbol: str) -> Regex:
        return Union(self.left._derive(symbol), self.right._derive(symbol))

    def __str__(self) -> str:
        return "%s|%s" % (self.left, self.right)


@dataclass(frozen=True)
class Concat(Regex):
    """The concatenation of two languages."""

    left: Regex
    right: Regex

    def nullable(self) -> bool:
        return self.left.nullable() and self.right.nullable()

    def symbols(self) -> FrozenSet[str]:
        return self.left.symbols() | self.right.symbols()

    def simplify(self, sort: bool = True) -> Regex:
        left = self.left.simplify(sort)
        right = self.right.simplify(sort)
        if isinstance(left, Empty) or isinstance(right, Empty):
            return Empty()
        if isinstance(left, Epsilon):
            return right
        if isinstance(right, Epsilon):
            return left
        return Concat(left, right)

    def _derive(self, symbol: str) -> Regex:
        head = Concat(self.left._derive(symbol), self.right)
        if self.left.nullable():
            return Union(head, self.right._derive(symbol))
        return head

    def __str__(self) -> str:
        parts = []
        for child in (self.left, self.right):
            if isinstance(child, Union):
                parts.append("(%s)" % child)
            else:
                parts.append(str(child))
        return "".join(parts)


@dataclass(frozen=True)
class Star(Regex):
    """The Kleene star of a language."""

    inner: Regex

    def nullable(self) -> bool:
        return True

    def symbols(self) -> FrozenSet[str]:
        return self.inner.symbols()

    def simplify(self, sort: bool = True) -> Regex:
        inner = self.inner.simplify(sort)
        if isinstance(inner, (Empty, Epsilon)):
            return Epsilon()
        if isinstance(inner, Star):
            return inner
        return Star(inner)

    def _derive(self, symbol: str) -> Regex:
        return Concat(self.inner._derive(symbol), self)

    def __str__(self) -> str:
        if isinstance(self.inner, (Symbol, Epsilon, Empty)):
            return "%s*" % self.inner
        return "(%s)*" % self.inner


class _Parser:
    """Recursive descent parser: union, concatenation, postfix, atom."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.position = 0

    def peek(self) -> Optional[str]:
        if self.position < len(self.text):
            return self.text[self.position]
        return None

    def take(self) -> Optional[str]:
        char = self.peek()
        self.position += 1
        return char

    def parse(self) -> Regex:
        tree = self.union()
        if self.peek() is not None:
            raise RegexSyntaxError(
                "unexpected %r at position %d" % (self.peek(), self.position)
            )
        return tree

    def union(self) -> Regex:
        tree = self.concat()
        while self.peek() == "|":
            self.take()
            tree = Union(tree, self.concat())
        return tree

    def concat(self) -> Regex:
        tree = None
        while self.peek() is not None and self.peek() not in "|)":
            factor = self.postfix()
            tree = factor if tree is None else Concat(tree, factor)
        return Epsilon() if tree is None else tree

    def postfix(self) -> Regex:
        tree = self.atom()
        while self.peek() is not None and self.peek() in "*+?":
            operator = self.take()
            if operator == "*":
                tree = Star(tree)
            elif operator == "+":
                tree = Concat(tree, Star(tree))
            else:
                tree = Union(Epsilon(), tree)
        return tree

    def atom(self) -> Regex:
        position = self.position
        char = self.take()
        if char == "(":
            if self.peek() == ")":
                self.take()
                return Epsilon()
            tree = self.union()
            if self.take() != ")":
                raise RegexSyntaxError("unclosed parenthesis")
            return tree
        if char == "\\":
            escaped = self.take()
            if escaped is None:
                raise RegexSyntaxError("dangling escape character")
            return Symbol(escaped)
        if char in "*+?":
            raise RegexSyntaxError(
                "operator %r without operand at position %d" % (char, position)
            )
        if char in OTHER_RESERVED:
            raise UnsupportedRegexOperator(
                "operator %r is not translated here" % char
            )
        if char == EMPTY_SET:
            return Empty()
        return Symbol(char)


def parse_regex(text: str) -> Regex:
    """Parse a regular expression into a syntax tree.

    Grammar: union ``|`` (lowest precedence), concatenation by
    juxtaposition, postfix ``*``, ``+`` and ``?``, parentheses, ``()`` for
    the empty word, a backslash to escape an operator, and the character
    U+2205 for the empty language. ``x+`` is read as ``xx*`` and ``x?`` as
    ``()|x``. Unions and concatenations associate to the left.

    Parameters
    ----------
    text : str
        The regular expression (the empty string is the empty word).

    Returns
    -------
    Regex
        The syntax tree.

    Raises
    ------
    UnsupportedRegexOperator
        If the text uses an automata-lib operator that is not translated
        here (``&``, ``.``, ``^``, ``{``, ``}``, ...).
    RegexSyntaxError
        If the text is not well formed (parentheses, operand missing).

    Complexity
    ----------
    O(|text|)

    References
    ----------
    Aho, Lam, Sethi, Ullman. Compilers: Principles, Techniques, and Tools
    (recursive descent parsing).
    """
    return _Parser(text).parse()
