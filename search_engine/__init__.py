"""Classical and heuristic state-space search algorithms.

Public API
----------
Graph          weighted graph container
GridProblem    2-D maze with 4-neighbour moves
bfs, dfs, uniform_cost, greedy_best_first, a_star
SearchResult   path / cost / expanded-node bookkeeping
"""

from .graph import Graph, GridProblem, ROMANIA_MAP, ROMANIA_STRAIGHT_LINE, dijkstra
from .uninformed import bfs, dfs, uniform_cost
from .heuristic import greedy_best_first, a_star
from .search_result import SearchResult

__all__ = [
    "Graph", "GridProblem", "ROMANIA_MAP", "ROMANIA_STRAIGHT_LINE", "dijkstra",
    "SearchResult", "bfs", "dfs", "uniform_cost", "greedy_best_first", "a_star",
]
