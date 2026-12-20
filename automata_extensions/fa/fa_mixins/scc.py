"""Module scc: defines SCCMixin."""

from typing import Any, FrozenSet, List

from ...utils.ordering import sorted_states


class SCCMixin:
    """Strongly connected components of the transition graph.

    Depends on ``GraphMixin`` (successor map).
    """

    __slots__ = ()

    def strongly_connected_components(self) -> List[FrozenSet[Any]]:
        """Return the strongly connected components (Tarjan, iterative).

        All states are considered, accessible or not. Components come in
        the order in which Tarjan's algorithm completes them (a component
        is listed before the components that can reach it).

        Parameters
        ----------
        None

        Returns
        -------
        list
            One frozenset of states per component; they partition the
            states of the automaton.

        Complexity
        ----------
        O(|Q| + |E|), plus the sorting of the neighbours.

        References
        ----------
        Tarjan, R. E. (1972). Depth-first search and linear graph
        algorithms. SIAM Journal on Computing 1(2).
        """
        successors = self._successor_map()
        index = {}
        lowlink = {}
        on_stack = set()
        stack: List[Any] = []
        components: List[FrozenSet[Any]] = []
        counter = 0

        for root in sorted_states(self.states):
            if root in index:
                continue
            index[root] = lowlink[root] = counter
            counter += 1
            stack.append(root)
            on_stack.add(root)
            work = [(root, iter(sorted_states(successors[root])))]
            while work:
                node, neighbours = work[-1]
                descended = False
                for following in neighbours:
                    if following not in index:
                        index[following] = lowlink[following] = counter
                        counter += 1
                        stack.append(following)
                        on_stack.add(following)
                        work.append(
                            (following,
                             iter(sorted_states(successors[following])))
                        )
                        descended = True
                        break
                    if following in on_stack:
                        lowlink[node] = min(lowlink[node], index[following])
                if descended:
                    continue
                work.pop()
                if work:
                    parent = work[-1][0]
                    lowlink[parent] = min(lowlink[parent], lowlink[node])
                if lowlink[node] == index[node]:
                    members = set()
                    while True:
                        member = stack.pop()
                        on_stack.discard(member)
                        members.add(member)
                        if member == node:
                            break
                    components.append(frozenset(members))
        return components

    def is_strongly_connected(self) -> bool:
        """Tell whether the whole graph is a single component.

        Parameters
        ----------
        None

        Returns
        -------
        bool
            True if every state reaches every other state.

        Complexity
        ----------
        O(|Q| + |E|)

        References
        ----------
        Tarjan, R. E. (1972). Depth-first search and linear graph
        algorithms. SIAM Journal on Computing 1(2).
        """
        return len(self.strongly_connected_components()) == 1
