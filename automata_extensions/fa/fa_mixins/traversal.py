"""Module traversal: defines TraversalMixin."""

from collections import deque
from typing import Any, Dict, FrozenSet, Iterable, List

from ...utils.ordering import sorted_states

Neighbours = Dict[Any, FrozenSet[Any]]


class TraversalMixin:
    """Breadth-first and depth-first exploration of the transition graph.

    Neighbours are visited in the order of ``sorted_states`` so that the
    result is deterministic. Depends on ``GraphMixin`` (successor map).
    """

    __slots__ = ()

    def _resolve_start(self, start: Any) -> Any:
        """Return ``start`` (the initial state if None), after checking it."""
        if start is None:
            return self.initial_state
        self._check_state(start)
        return start

    def _bfs_order(
        self, starts: Iterable[Any], neighbours: Neighbours
    ) -> List[Any]:
        """Breadth-first order over the graph given by ``neighbours``."""
        order: List[Any] = []
        seen = set()
        queue = deque()
        for start in sorted_states(starts):
            if start not in seen:
                seen.add(start)
                queue.append(start)
        while queue:
            state = queue.popleft()
            order.append(state)
            for following in sorted_states(neighbours.get(state, ())):
                if following not in seen:
                    seen.add(following)
                    queue.append(following)
        return order

    def _dfs_order_iterative(
        self, starts: Iterable[Any], neighbours: Neighbours
    ) -> List[Any]:
        """Depth-first preorder with an explicit stack."""
        order: List[Any] = []
        seen = set()
        stack = list(reversed(sorted_states(starts)))
        while stack:
            state = stack.pop()
            if state in seen:
                continue
            seen.add(state)
            order.append(state)
            for following in reversed(
                sorted_states(neighbours.get(state, ()))
            ):
                if following not in seen:
                    stack.append(following)
        return order

    def _dfs_order_recursive(
        self, starts: Iterable[Any], neighbours: Neighbours
    ) -> List[Any]:
        """Depth-first preorder by recursion (limited by Python's depth)."""
        order: List[Any] = []
        seen = set()

        def visit(state: Any) -> None:
            seen.add(state)
            order.append(state)
            for following in sorted_states(neighbours.get(state, ())):
                if following not in seen:
                    visit(following)

        for start in sorted_states(starts):
            if start not in seen:
                visit(start)
        return order

    def bfs(self, start: Any = None) -> List[Any]:
        """Breadth-first traversal of the states reachable from ``start``.

        Parameters
        ----------
        start : Any, optional
            Starting state; the initial state when omitted.

        Returns
        -------
        list
            Reachable states in the order they are dequeued; neighbours
            are enqueued in the order given by ``sorted_states``.

        Complexity
        ----------
        O(|Q| + |E|), plus the sorting of the neighbours.

        References
        ----------
        Cormen, Leiserson, Rivest, Stein. Introduction to Algorithms
        (breadth-first search).
        """
        first = self._resolve_start(start)
        return self._bfs_order([first], self._successor_map())

    def dfs(self, start: Any = None, recursive: bool = False) -> List[Any]:
        """Depth-first traversal of the states reachable from ``start``.

        Parameters
        ----------
        start : Any, optional
            Starting state; the initial state when omitted.
        recursive : bool, optional
            Use recursion instead of an explicit stack (same result, but
            limited by the recursion depth of Python). Default False.

        Returns
        -------
        list
            Reachable states in preorder; neighbours are explored in the
            order given by ``sorted_states``.

        Complexity
        ----------
        O(|Q| + |E|), plus the sorting of the neighbours.

        References
        ----------
        Cormen, Leiserson, Rivest, Stein. Introduction to Algorithms
        (depth-first search).
        """
        first = self._resolve_start(start)
        successors = self._successor_map()
        if recursive:
            return self._dfs_order_recursive([first], successors)
        return self._dfs_order_iterative([first], successors)
