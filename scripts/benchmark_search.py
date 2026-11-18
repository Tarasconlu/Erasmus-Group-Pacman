"""Benchmark script for US2.8: Comparing DFS, BFS, A*, and Greedy pathfinding.

Evaluates 25 deterministic start/goal pairs across classic.txt.
Measures:
- Path Length
- Expanded Nodes
- Runtime (ms)
"""
import csv
import time
from pacman.model.maze import Maze
from pacman.search.bfs import BFSPathFinder
from pacman.search.dfs import DFSPathFinder
from pacman.search.astar import AStarPathFinder
from pacman.search.greedy import GreedyBestFirstPathFinder


# 25 fixed start/target pairs covering short paths, long cross-map paths, warp tunnel traversals, and corner targets
BENCHMARK_PAIRS = [
    # Short corridor moves
    ((1, 1), (1, 5)),
    ((1, 1), (6, 1)),
    ((13, 11), (13, 14)),
    ((13, 11), (15, 11)),
    ((26, 29), (21, 29)),
    # Medium cross-corridor moves
    ((1, 1), (12, 1)),
    ((1, 1), (1, 14)),
    ((26, 1), (15, 1)),
    ((1, 29), (1, 20)),
    ((26, 29), (13, 23)),
    # Long-distance cross-map moves
    ((1, 1), (26, 29)),
    ((26, 1), (1, 29)),
    ((1, 29), (26, 1)),
    ((13, 11), (1, 1)),
    ((13, 11), (26, 1)),
    ((13, 11), (1, 29)),
    ((13, 11), (26, 29)),
    ((9, 14), (18, 14)),
    # Traversals through warp tunnels
    ((1, 14), (26, 14)),
    ((2, 14), (25, 14)),
    ((0, 14), (27, 14)),
    ((6, 14), (21, 14)),
    # Asymmetric corner-to-corner moves
    ((6, 5), (21, 23)),
    ((21, 5), (6, 23)),
    ((12, 20), (15, 8)),
]


def run_benchmark():
    maze = Maze.load("maps/classic.txt")

    algorithms = {
        "DFS": DFSPathFinder(),
        "BFS": BFSPathFinder(),
        "A*": AStarPathFinder(),
        "Greedy": GreedyBestFirstPathFinder(),
    }

    results = []

    print(f"{'Pair':<20} | {'Alg':<7} | {'Len':<5} | {'Exp Nodes':<10} | {'Time (ms)':<10}")
    print("-" * 62)

    for start, goal in BENCHMARK_PAIRS:
        pair_str = f"{start}->{goal}"
        for name, finder in algorithms.items():
            # Warm-up run then measure timing across multiple iterations for precision
            finder.find_path(maze, start, goal, agent=1)

            iterations = 50
            t0 = time.perf_counter()
            for _ in range(iterations):
                path, expanded = finder.find_path(maze, start, goal, agent=1)
            elapsed_ms = ((time.perf_counter() - t0) / iterations) * 1000.0

            length = len(path)
            results.append({
                "pair": pair_str,
                "start": start,
                "goal": goal,
                "algorithm": name,
                "path_length": length,
                "expanded_nodes": expanded,
                "time_ms": elapsed_ms,
            })
            print(f"{pair_str:<20} | {name:<7} | {length:<5} | {expanded:<10} | {elapsed_ms:<10.3f}")

    # Summary averages
    print("\n" + "=" * 62)
    print("AVERAGE SUMMARY (25 PAIRS):")
    print(f"{'Algorithm':<10} | {'Avg Path Length':<16} | {'Avg Expanded Nodes':<18} | {'Avg Time (ms)':<15}")
    print("-" * 65)

    summary = {}
    for name in algorithms.keys():
        alg_results = [r for r in results if r["algorithm"] == name]
        avg_len = sum(r["path_length"] for r in alg_results) / len(alg_results)
        avg_exp = sum(r["expanded_nodes"] for r in alg_results) / len(alg_results)
        avg_time = sum(r["time_ms"] for r in alg_results) / len(alg_results)
        summary[name] = {"avg_len": avg_len, "avg_exp": avg_exp, "avg_time": avg_time}
        print(f"{name:<10} | {avg_len:<16.2f} | {avg_exp:<18.2f} | {avg_time:<15.3f}")

    # Export to results/search_benchmark.csv
    csv_file = "results/search_benchmark.csv"
    with open(csv_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["pair", "start", "goal", "algorithm", "path_length", "expanded_nodes", "time_ms"])
        writer.writeheader()
        writer.writerows(results)
    print(f"\nDetailed CSV exported to {csv_file}")

    return summary


if __name__ == "__main__":
    run_benchmark()
