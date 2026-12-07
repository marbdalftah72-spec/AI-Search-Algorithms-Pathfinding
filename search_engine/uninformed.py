"""Uninformed (blind) search strategies: BFS, DFS, uniform-cost search."""
import time
from collections import deque
from typing import Callable, Dict, List, Tuple

from .search_result import SearchResult

Neighbours = Callable[[object], List[Tuple[object, float]]]


def _reconstruct(parent: Dict[object, object], node: object) -> List[object]:
    path = [node]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return list(reversed(path))


def bfs(neighbours: Neighbours, start, goal, name: str = "BFS") -> SearchResult:
    """Breadth-first search: FIFO frontier, complete, optimal for unit costs."""
    t0 = time.perf_counter()
    frontier = deque([start])
    parent = {start: None}
    expanded = generated = 0
    peak = 1
    while frontier:
        peak = max(peak, len(frontier))
        node = frontier.popleft()
        expanded += 1
        if node == goal:
            return SearchResult(name, _reconstruct(parent, node), _unit_cost(parent, node),
                                expanded, generated, peak)
        for nb, _ in neighbours(node):
            generated += 1
            if nb not in parent:
                parent[nb] = node
                frontier.append(nb)
    return SearchResult(name, None, float("inf"), expanded, generated, peak)


def _unit_cost(parent: Dict[object, object], node: object) -> float:
    depth = 0
    while parent[node] is not None:
        node = parent[node]
        depth += 1
    return float(depth)


def dfs(neighbours: Neighbours, start, goal, name: str = "DFS") -> SearchResult:
    """Depth-first search: LIFO frontier, not optimal, low memory."""
    stack = [(start, [start], 0.0)]
    seen = set()
    expanded = generated = 0
    peak = 1
    while stack:
        peak = max(peak, len(stack))
        node, path, cost = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        expanded += 1
        if node == goal:
            return SearchResult(name, path, cost, expanded, generated, peak)
        for nb, w in neighbours(node):
            generated += 1
            if nb not in seen:
                stack.append((nb, path + [nb], cost + w))
    return SearchResult(name, None, float("inf"), expanded, generated, peak)


def uniform_cost(neighbours: Neighbours, start, goal, name: str = "UCS") -> SearchResult:
    """Uniform-cost search (Dijkstra): optimal for non-negative edge costs."""
    import heapq
    counter = 0
    frontier = [(0.0, counter, start)]
    best = {start: 0.0}
    parent = {start: None}
    expanded = generated = 0
    peak = 1
    while frontier:
        peak = max(peak, len(frontier))
        cost, _, node = heapq.heappop(frontier)
        if cost > best.get(node, float("inf")):
            continue
        expanded += 1
        if node == goal:
            return SearchResult(name, _reconstruct(parent, node), cost, expanded, generated, peak)
        for nb, w in neighbours(node):
            generated += 1
            new_cost = cost + w
            if new_cost < best.get(nb, float("inf")):
                best[nb] = new_cost
                parent[nb] = node
                counter += 1
                heapq.heappush(frontier, (new_cost, counter, nb))
    return SearchResult(name, None, float("inf"), expanded, generated, peak)
