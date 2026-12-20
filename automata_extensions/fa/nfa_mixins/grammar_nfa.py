"""Module grammar_nfa: defines GrammarNFAMixin."""

from ...grammar.grammar import Grammar
from ...utils.construction import fresh_name, nfa_from_rows
from ...utils.ordering import sorted_states


class GrammarNFAMixin:
    """Regular grammar to NFA (item 55)."""

    __slots__ = ()

    @classmethod
    def from_grammar(cls, grammar: Grammar):
        """Return the NFA of a right-linear grammar.

        Every variable is a state and the start variable is the initial
        state. A production A -> a B gives a transition A -a-> B; A -> B
        gives an epsilon-transition; A -> a gives a transition to a new
        final state named "final" (quotes are added until it is fresh);
        A -> epsilon makes A final. A production with several terminals
        goes through new intermediate states (variable, number of the
        production, position).

        Parameters
        ----------
        grammar : Grammar
            A right-linear grammar.

        Returns
        -------
        ExtendedNFA
            A new NFA whose alphabet is the set of terminals.

        Raises
        ------
        ValueError
            If the grammar is not right-linear.

        Complexity
        ----------
        O(size of the grammar)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation (regular grammars and automata).
        """
        if not grammar.is_right_linear():
            raise ValueError(
                "only right-linear (regular) grammars can be converted"
            )
        accept = fresh_name(grammar.variables, "final")
        rows = {variable: {} for variable in grammar.variables}
        rows[accept] = {}
        finals = {accept}
        for variable in sorted_states(grammar.variables):
            for number, rhs in enumerate(grammar.productions[variable]):
                head, tail = grammar.linear_parts(rhs)
                target = accept if tail is None else tail
                if not head:
                    if tail is None:
                        finals.add(variable)
                    else:
                        rows[variable].setdefault("", set()).add(tail)
                    continue
                current = variable
                for position, symbol in enumerate(head):
                    if position == len(head) - 1:
                        following = target
                    else:
                        following = (variable, number, position + 1)
                        rows.setdefault(following, {})
                    rows[current].setdefault(symbol, set()).add(following)
                    current = following
        return nfa_from_rows(rows, grammar.terminals, grammar.start, finals)

    @classmethod
    def from_grammar_string(cls, text: str):
        """Return the NFA of a grammar written as text.

        The text is read by ``Grammar.from_string``, for example
        "S -> aS | b".

        Parameters
        ----------
        text : str
            The grammar, one line per variable.

        Returns
        -------
        ExtendedNFA
            A new NFA.

        Raises
        ------
        ValueError
            If the text is malformed or the grammar is not right-linear.

        Complexity
        ----------
        O(|text|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return cls.from_grammar(Grammar.from_string(text))
