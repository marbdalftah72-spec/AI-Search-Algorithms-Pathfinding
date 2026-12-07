"""Correctness tests for the search package (stdlib unittest, no deps)."""
import itertools
import unittest

from search_engine import (ROMANIA_MAP, ROMANIA_STRAIGHT_LINE, a_star, bfs, dfs,
                           dijkstra, greedy_best_first, uniform_cost)
from run_demo import generate_maze


class TestRomania(unittest.TestCase):
    def setUp(self):
        self.graph = ROMANIA_MAP()
        self.h = lambda n: ROMANIA_STRAIGHT_LINE.get(n, 0.0)

    def test_ucs_matches_dijkstra_for_every_pair(self):
        for start, goal in itertools.permutations(self.graph.nodes, 2):
            ref_path, ref_cost = dijkstra(self.graph, start, goal)
            res = uniform_cost(self.graph.neighbours, start, goal)
            self.assertAlmostEqual(res.cost, ref_cost, places=6,
                                   msg=f"UCS cost mismatch {start}->{goal}")

    def test_a_star_is_optimal_on_every_pair(self):
        for start, goal in itertools.permutations(self.graph.nodes, 2):
            ucs = uniform_cost(self.graph.neighbours, start, goal)
            astar = a_star(self.graph.neighbours, start, goal, self.h)
            self.assertAlmostEqual(astar.cost, ucs.cost, places=6)

    def test_a_star_expands_fewer_nodes_on_average(self):
        # A* is not guaranteed to expand fewer nodes on every single pair (a
        # goal next door is trivially cheap for UCS too), but it must win on
        # average over the whole map.
        pairs = list(itertools.permutations(self.graph.nodes, 2))
        ucs_total = sum(uniform_cost(self.graph.neighbours, s, g).expanded for s, g in pairs)
        astar_total = sum(a_star(self.graph.neighbours, s, g, self.h).expanded for s, g in pairs)
        self.assertLessEqual(astar_total, ucs_total)
        u = uniform_cost(self.graph.neighbours, "Arad", "Bucharest")
        a = a_star(self.graph.neighbours, "Arad", "Bucharest", self.h)
        self.assertLess(a.expanded, u.expanded)

    def test_a_star_returns_a_valid_connected_path(self):
        res = a_star(self.graph.neighbours, "Arad", "Bucharest", self.h)
        self.assertTrue(res.found)
        self.assertEqual(res.path[0], "Arad")
        self.assertEqual(res.path[-1], "Bucharest")
        for u, v in zip(res.path, res.path[1:]):
            self.assertTrue(any(nb == v for nb, _ in self.graph.neighbours(u)))

    def test_straight_line_heuristic_is_admissible(self):
        for node in self.graph.nodes:
            _, true_cost = dijkstra(self.graph, node, "Bucharest")
            self.assertLessEqual(self.h(node), true_cost + 1e-9, msg=node)

    def test_bfs_and_dfs_find_some_path(self):
        for fn in (bfs, dfs):
            res = fn(self.graph.neighbours, "Arad", "Bucharest")
            self.assertTrue(res.found)
            self.assertEqual(res.path[0], "Arad")
            self.assertEqual(res.path[-1], "Bucharest")

    def test_greedy_finds_a_path(self):
        res = greedy_best_first(self.graph.neighbours, "Arad", "Bucharest", self.h)
        self.assertTrue(res.found)

    def test_unreachable_goal_is_reported(self):
        g = ROMANIA_MAP()
        g.add_node("Atlantis")
        for fn in (bfs, dfs, uniform_cost):
            self.assertFalse(fn(g.neighbours, "Arad", "Atlantis").found)


class TestMaze(unittest.TestCase):
    def test_all_optimal_algorithms_agree_on_maze(self):
        for seed in (1, 5, 9):
            m = generate_maze(15, seed=seed)
            b = bfs(m.neighbours, m.start, m.goal)
            u = uniform_cost(m.neighbours, m.start, m.goal)
            a = a_star(m.neighbours, m.start, m.goal, m.heuristic)
            self.assertEqual(b.cost, u.cost)
            self.assertEqual(u.cost, a.cost)

    def test_manhattan_is_admissible_on_an_open_grid(self):
        # With no walls, Manhattan distance is exactly the true cost, so A*
        # must be optimal there.
        from search_engine import GridProblem
        grid = ["." * 10 for _ in range(10)]
        m = GridProblem(grid, (0, 0), (9, 9))
        for r in range(10):
            for c in range(10):
                d = uniform_cost(m.neighbours, (r, c), m.goal).cost
                self.assertLessEqual(m.heuristic((r, c)), d + 1e-9)

    def test_a_star_matches_optimal_cost_on_benchmark_mazes(self):
        # Walls can make Manhattan overestimate, so optimality is measured on
        # the benchmark instances rather than assumed. See README.
        for seed in range(1, 11):
            m = generate_maze(21, seed=seed)
            u = uniform_cost(m.neighbours, m.start, m.goal)
            a = a_star(m.neighbours, m.start, m.goal, m.heuristic)
            self.assertEqual(a.cost, u.cost, msg=f"seed {seed}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
