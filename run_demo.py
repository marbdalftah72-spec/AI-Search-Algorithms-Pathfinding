#!/usr/bin/env python3
"""Run every search algorithm on the Romania road map and a maze.

    python3 run_demo.py                    # Arad -> Bucharest
    python3 run_demo.py --start Iasi --goal Eforie
    python3 run_demo.py --maze             # 25x25 generated maze
"""
import argparse
import random

from search_engine import (ROMANIA_MAP, ROMANIA_STRAIGHT_LINE, GridProblem,
                           a_star, bfs, dfs, greedy_best_first, uniform_cost)


def generate_maze(size: int = 25, seed: int = 7) -> GridProblem:
    """Depth-first carved maze on an odd-sized grid, deterministic per seed."""
    rng = random.Random(seed)
    grid = [["#"] * size for _ in range(size)]

    def carve(r, c):
        grid[r][c] = "."
        moves = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        rng.shuffle(moves)
        for dr, dc in moves:
            nr, nc = r + dr, c + dc
            if 1 <= nr < size - 1 and 1 <= nc < size - 1 and grid[nr][nc] == "#":
                grid[r + dr // 2][c + dc // 2] = "."
                carve(nr, nc)

    carve(1, 1)
    # Knock out a few interior walls so the maze has loops: several distinct
    # routes exist, which is what makes heuristic search pay off.
    for r in range(2, size - 2):
        for c in range(2, size - 2):
            if grid[r][c] == "#" and rng.random() < 0.12:
                grid[r][c] = "."
    return GridProblem(["".join(row) for row in grid], (1, 1), (size - 2, size - 2))


def run_romania(start: str, goal: str) -> None:
    graph = ROMANIA_MAP()
    h = lambda node: ROMANIA_STRAIGHT_LINE.get(node, 0.0)
    nb = graph.neighbours
    print(f"Romania road map: {start} -> {goal}  ({len(graph)} cities)\n")
    for fn in (bfs, dfs, uniform_cost, greedy_best_first, a_star):
        if fn in (greedy_best_first, a_star):
            res = fn(nb, start, goal, h)
        else:
            res = fn(nb, start, goal)
        print(" ", res)


def run_maze(size: int = 25) -> None:
    problem = generate_maze(size)
    nb = problem.neighbours
    print(f"\n{size}x{size} maze: {problem.start} -> {problem.goal}\n")
    for fn in (bfs, dfs, uniform_cost, greedy_best_first, a_star):
        if fn in (greedy_best_first, a_star):
            res = fn(nb, problem.start, problem.goal, problem.heuristic)
        else:
            res = fn(nb, problem.start, problem.goal)
        print(" ", res)
    best = a_star(nb, problem.start, problem.goal, problem.heuristic)
    print("\nA* solution drawn on the maze:\n")
    print(problem.render(best.path))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="Arad")
    ap.add_argument("--goal", default="Bucharest")
    ap.add_argument("--maze", action="store_true", help="also run the generated maze")
    ap.add_argument("--size", type=int, default=25)
    args = ap.parse_args()
    run_romania(args.start, args.goal)
    if args.maze:
        run_maze(args.size)
