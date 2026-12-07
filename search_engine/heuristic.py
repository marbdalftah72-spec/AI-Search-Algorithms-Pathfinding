"""Heuristic (informed) search: greedy best-first and A*."""
import heapq
from typing import Callable, Dict, List, Optional, Tuple

from .search_result import SearchResult

Neighbours = Callable[[object], List[Tuple[object, float]]]


def _reconstruct(parent: Dict[object, object], node: object) -> List[object]:
    path = [node]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return list(reversed(path))


def greedy_best_first(neighbours: Neighbours, start, goal,
                      heuristic: Callable[[object], float],
                      name: str = "Greedy") -> SearchResult:
    """Greedy best-first search: orders the frontier by h(n) only. Not optimal."""
    counter = 0
    frontier = [(heuristic(start), counter, start)]
    parent = {start: None}
    seen = set()
    expanded = generated = 0
    peak = 1
    while frontier:
        peak = max(peak, len(frontier))
        _, _, node = heapq.heappop(frontier)
        if node in seen:
            continue
        seen.add(node)
        expanded += 1
        if node == goal:
            path = _reconstruct(parent, node)
            return SearchResult(name, path, _path_cost(neighbours, path), expanded, generated, peak)
        for nb, _ in neighbours(node):
            generated += 1
            if nb not in seen:
                parent.setdefault(nb, node)
                counter += 1
                heapq.heappush(frontier, (heuristic(nb), counter, nb))
    return SearchResult(name, None, float("inf"), expanded, generated, peak)


def _path_cost(neighbours: Neighbours, path: List[object]) -> float:
    total = 0.0
    for a, b in zip(path, path[1:]):
        for nb, w in neighbours(a):
            if nb == b:
                total += w
                break
    return total


def a_star(neighbours: Neighbours, start, goal, heuristic: Callable[[object], float],
           name: str = "A*") -> SearchResult:
    """A* search: f(n) = g(n) + h(n). Optimal when h is admissible and consistent."""
    counter = 0
    frontier = [(heuristic(start), 0.0, counter, start)]
    best = {start: 0.0}
    parent = {start: None}
    expanded = generated = 0
    peak = 1
    while frontier:
        peak = max(peak, len(frontier))
        _, g, _, node = heapq.heappop(frontier)
        if g > best.get(node, float("inf")):
            continue
        expanded += 1
        if node == goal:
            return SearchResult(name, _reconstruct(parent, node), g, expanded, generated, peak)
        for nb, w in neighbours(node):
            generated += 1
            new_g = g + w
            if new_g < best.get(nb, float("inf")):
                best[nb] = new_g
                parent[nb] = node
                counter += 1
                heapq.heappush(frontier, (new_g + heuristic(nb), new_g, counter, nb))
    return SearchResult(name, None, float("inf"), expanded, generated, peak)


# --- Backwards-compatible dict-based helpers (the original public API) -------
def a_star_search(graph: Dict[str, List[Tuple[str, float]]],
                  heuristics: Dict[str, float],
                  start: str,
                  goal: str) -> Tuple[Optional[List[str]], float, int]:
    """A* over a plain adjacency dict, returning (path, cost, nodes_expanded)."""
    nb = lambda node: graph.get(node, [])
    res = a_star(nb, start, goal, lambda n: heuristics.get(n, 0.0))
    return res.path, res.cost, res.expanded


def greedy_search(graph: Dict[str, List[Tuple[str, float]]],
                  heuristics: Dict[str, float],
                  start: str,
                  goal: str) -> Tuple[Optional[List[str]], float, int]:
    """Greedy best-first over a plain adjacency dict."""
    nb = lambda node: graph.get(node, [])
    res = greedy_best_first(nb, start, goal, lambda n: heuristics.get(n, 0.0))
    return res.path, res.cost, res.expanded
