"""Graph containers and the benchmark problems used in this repository."""
import heapq
from typing import Dict, Iterable, List, Optional, Tuple


class Graph:
    """Weighted graph stored as an adjacency dictionary."""

    def __init__(self, directed: bool = False):
        self.directed = directed
        self._adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, node: str) -> None:
        self._adj.setdefault(node, [])

    def add_edge(self, u: str, v: str, cost: float = 1.0) -> None:
        self.add_node(u)
        self.add_node(v)
        self._adj[u].append((v, float(cost)))
        if not self.directed:
            self._adj[v].append((u, float(cost)))

    def neighbours(self, node: str) -> List[Tuple[str, float]]:
        return self._adj.get(node, [])

    @property
    def nodes(self) -> Iterable[str]:
        return self._adj.keys()

    def __len__(self) -> int:
        return len(self._adj)


class GridProblem:
    """2-D grid maze. '#' is a wall, everything else is walkable."""

    def __init__(self, grid: List[str], start: Tuple[int, int], goal: Tuple[int, int]):
        self.grid = grid
        self.start = start
        self.goal = goal
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0
        if not self.walkable(start) or not self.walkable(goal):
            raise ValueError("start and goal must be walkable cells")

    def walkable(self, cell: Tuple[int, int]) -> bool:
        r, c = cell
        return 0 <= r < self.height and 0 <= c < self.width and self.grid[r][c] != "#"

    def neighbours(self, cell: Tuple[int, int]) -> List[Tuple[Tuple[int, int], float]]:
        r, c = cell
        out = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if self.walkable(nxt):
                out.append((nxt, 1.0))
        return out

    @staticmethod
    def manhattan(a: Tuple[int, int], b: Tuple[int, int]) -> float:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def heuristic(self, cell: Tuple[int, int]) -> float:
        return self.manhattan(cell, self.goal)

    def render(self, path: Optional[List[Tuple[int, int]]] = None) -> str:
        marks = set(path or [])
        lines = []
        for r, row in enumerate(self.grid):
            line = ""
            for c, ch in enumerate(row):
                if (r, c) == self.start:
                    line += "S"
                elif (r, c) == self.goal:
                    line += "G"
                elif (r, c) in marks:
                    line += "*"
                else:
                    line += ch
            lines.append(line)
        return "\n".join(lines)


# --- Benchmark problem 1: the AIMA "Romania" road map -----------------------
ROMANIA_ROADS: List[Tuple[str, str, float]] = [
    ("Arad", "Zerind", 75), ("Arad", "Sibiu", 140), ("Arad", "Timisoara", 118),
    ("Zerind", "Oradea", 71), ("Oradea", "Sibiu", 151),
    ("Timisoara", "Lugoj", 111), ("Lugoj", "Mehadia", 70),
    ("Mehadia", "Dobreta", 75), ("Dobreta", "Craiova", 120),
    ("Craiova", "Pitesti", 138), ("Craiova", "Rimnicu Vilcea", 146),
    ("Sibiu", "Fagaras", 99), ("Sibiu", "Rimnicu Vilcea", 80),
    ("Rimnicu Vilcea", "Pitesti", 97), ("Pitesti", "Bucharest", 101),
    ("Fagaras", "Bucharest", 211), ("Bucharest", "Giurgiu", 90),
    ("Bucharest", "Urziceni", 85), ("Urziceni", "Hirsova", 98),
    ("Hirsova", "Eforie", 86), ("Urziceni", "Vaslui", 142),
    ("Vaslui", "Iasi", 92), ("Iasi", "Neamt", 87),
]

ROMANIA_STRAIGHT_LINE: Dict[str, float] = {
    "Arad": 366, "Bucharest": 0, "Craiova": 160, "Dobreta": 242, "Eforie": 161,
    "Fagaras": 178, "Giurgiu": 77, "Hirsova": 151, "Iasi": 226, "Lugoj": 244,
    "Mehadia": 241, "Neamt": 234, "Oradea": 380, "Pitesti": 98,
    "Rimnicu Vilcea": 193, "Sibiu": 253, "Timisoara": 329, "Urziceni": 80,
    "Vaslui": 199, "Zerind": 374,
}


def ROMANIA_MAP() -> Graph:
    """Return a fresh Graph of the AIMA Romania road map."""
    g = Graph()
    for u, v, w in ROMANIA_ROADS:
        g.add_edge(u, v, w)
    return g


def dijkstra(graph: Graph, start: str, goal: str) -> Tuple[Optional[List[str]], float]:
    """Reference shortest path, used to verify UCS and A* optimality."""
    dist = {start: 0.0}
    prev: Dict[str, str] = {}
    pq = [(0.0, start)]
    while pq:
        d, node = heapq.heappop(pq)
        if node == goal:
            path = [goal]
            while path[-1] != start:
                path.append(prev[path[-1]])
            return list(reversed(path)), d
        if d > dist.get(node, float("inf")):
            continue
        for nb, w in graph.neighbours(node):
            nd = d + w
            if nd < dist.get(nb, float("inf")):
                dist[nb] = nd
                prev[nb] = node
                heapq.heappush(pq, (nd, nb))
    return None, float("inf")
