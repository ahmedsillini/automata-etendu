"""Module complement: defines ComplementMixin."""


class ComplementMixin:
    """Complement and universality of a DFA (items 22, 38).

    The name and the parameters of ``complement`` follow ``DFA.complement``
    of automata-lib; only the default of ``minify`` differs (False here).
    """

    __slots__ = ()

    def complement(self, retain_names: bool = False, minify: bool = False):
        """Return a DFA accepting exactly the words ``self`` rejects.

        The automaton is completed first, then final and non-final states
        are swapped (forgetting the completion gives a wrong complement).

        Parameters
        ----------
        retain_names : bool, optional
            Only used with ``minify``: name each state of the minimal
            automaton by a representative original state. Default False.
        minify : bool, optional
            Minimise the result with ``minimize``. Default False.

        Returns
        -------
        ExtendedDFA
            A new complete DFA; ``self`` is not modified.

        Complexity
        ----------
        O(|Q| * |Sigma|) without minification.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        completed = self.complete()
        parameters = dict(completed.input_parameters)
        parameters["final_states"] = (
            frozenset(completed.states) - frozenset(completed.final_states)
        )
        result = type(self)(**parameters)
        if minify:
            return result.minimize(keep_original_names=retain_names)
        return result

    def is_universal(self) -> bool:
        """Tell whether the automaton accepts every word of Sigma*.

        The language is universal iff its complement is empty. A partial
        DFA is never universal: its missing transitions reject words.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if every word over the alphabet is accepted.

        Complexity
        ----------
        O(|Q| * |Sigma|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages, and Computation.
        """
        return self.complement().is_empty()
