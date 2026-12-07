# 🗺️ Classical & Heuristic AI Search Algorithms in Python

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-11%20passing-brightgreen.svg)](#tests)
[![Dependencies](https://img.shields.io/badge/dependencies-none-lightgrey.svg)](#quickstart)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A working Python library of the five classic state-space search strategies — **BFS, DFS,
uniform-cost search, greedy best-first and A\*** — plus a benchmark harness that measures
them against each other on the AIMA Romania road map and on generated 21×21 mazes.

No third-party packages are needed to run the algorithms or the tests. `matplotlib` is
optional and only used to draw the benchmark chart.

Author: **Ammar Abdelfattah** — Artificial Intelligence course, Faculty of Engineering,
New Ismailia National University (NINU).

---

## Quickstart

```bash
git clone https://github.com/marbdalftah72-spec/AI-Search-Algorithms-Pathfinding.git
cd AI-Search-Algorithms-Pathfinding

python3 run_demo.py                 # Romania: Arad -> Bucharest
python3 run_demo.py --maze          # + a generated 25x25 maze with the A* path drawn
python3 run_demo.py --start Iasi --goal Eforie
python3 -m unittest discover -s tests -v   # 11 tests
python3 benchmark.py                # writes results/benchmark.md and results/benchmark.png
```

Requires Python 3.9+. Nothing to `pip install` unless you want the chart:

```bash
pip install matplotlib   # optional
```

## Using it as a library

```python
from search_engine import ROMANIA_MAP, ROMANIA_STRAIGHT_LINE, a_star

graph = ROMANIA_MAP()
h = lambda city: ROMANIA_STRAIGHT_LINE[city]

result = a_star(graph.neighbours, "Arad", "Bucharest", h)
print(result.path, result.cost, result.expanded)
# ['Arad', 'Sibiu', 'Rimnicu Vilcea', 'Pitesti', 'Bucharest'] 418.0 6
```

Every call returns a `SearchResult` with `path`, `cost`, `expanded`, `generated`,
`frontier_peak` and `found`, so the strategies can be compared directly instead of
printing as they go.

## Algorithms

| Strategy | Frontier | Complete? | Optimal? | Notes |
|---|---|---|---|---|
| BFS | FIFO queue | yes (finite) | yes, unit costs only | counts hops, ignores edge weights |
| DFS | LIFO stack | no (cyclic graphs) | no | lowest memory, first path found |
| UCS | priority queue on g(n) | yes | yes | Dijkstra with a goal test on expansion |
| Greedy best-first | priority queue on h(n) | no | no | fast, easily misled by the heuristic |
| A* | priority queue on f = g + h | yes | yes, with admissible h | expands the fewest nodes of the optimal set |

## Measured results

Produced by `python3 benchmark.py` (full output in [`results/benchmark.md`](results/benchmark.md)).

**Romania road map, Arad → Bucharest** (20 cities, 23 edges, true optimum 418):

| Algorithm | Path cost | Nodes expanded | Time (ms) |
|---|---:|---:|---:|
| BFS | 3 hops | 9 | 0.03 |
| DFS | 838 | 9 | 0.01 |
| UCS | 418 | 13 | 0.03 |
| Greedy | 450 | 4 | 0.01 |
| A* | 418 | 6 | 0.02 |

A* reaches the optimal 418 while expanding 6 nodes against UCS's 13. DFS returns a route
that costs twice the optimum.

**30 generated 21×21 mazes** (mean per maze):

| Algorithm | Mean path cost | Mean nodes expanded | Mean time (ms) |
|---|---:|---:|---:|
| BFS | 47.8 | 182.2 | 0.37 |
| DFS | 73.9 | 107.7 | 0.23 |
| UCS | 47.8 | 182.2 | 0.51 |
| Greedy | 53.1 | 69.0 | 0.26 |
| A* | 47.8 | 114.2 | 0.35 |

A* returned the optimal cost on **30/30** mazes while expanding 37% fewer nodes than UCS.
Greedy best-first expanded the fewest nodes of all (69) but was optimal on only 40% of the
mazes, which is the trade-off the benchmark is there to show.

![benchmark](results/benchmark.png)

**One honesty note on the maze heuristic:** Manhattan distance is admissible on an open
grid but can *overestimate* once walls force a detour, so A* optimality on walled mazes is
measured here, not assumed. The tests check admissibility directly on an open grid, check
A* = UCS cost on every ordered pair of the Romania map, and check A* = optimal cost across
the benchmark mazes.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

11 tests, all standard library:

- UCS matches a reference Dijkstra implementation for **every ordered pair** of the 20 cities.
- A* returns the same optimal cost as UCS for every ordered pair, and expands no more nodes in total.
- A* paths are connected (each hop is a real edge).
- The straight-line heuristic is admissible for every city against the true distance to Bucharest.
- Manhattan is admissible on an open grid.
- A* matches the optimal cost on benchmark mazes.
- BFS, DFS and greedy all find a path; unreachable goals are reported as `found=False`.

## Repository layout

```
AI-Search-Algorithms-Pathfinding/
├── search_engine/
│   ├── graph.py           # Graph, GridProblem, Romania map, reference Dijkstra
│   ├── uninformed.py      # BFS, DFS, uniform-cost search
│   ├── heuristic.py       # greedy best-first, A*, dict-based helpers
│   ├── search_result.py   # shared SearchResult dataclass
│   └── __init__.py
├── run_demo.py            # CLI demo, deterministic maze generator
├── benchmark.py           # 30-maze benchmark -> results/benchmark.md + .png
├── results/               # benchmark.md, benchmark.json, benchmark.png
└── tests/test_search.py   # 11 unittest tests
```

## References

- Russell & Norvig, *Artificial Intelligence: A Modern Approach*, ch. 3 — the Romania map
  and the straight-line distances to Bucharest come from this book.
- Dijkstra, E. W. (1959), *A note on two problems in connexion with graphs*.

## License

MIT — see [LICENSE](LICENSE).
