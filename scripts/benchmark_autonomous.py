"""Headless benchmark script for Pac-Man autonomous agents (Sprint 3).

Runs games without Pygame rendering, comparing Reflex, Minimax, and AlphaBeta
across different search depths and sensing radii.
"""
from __future__ import annotations

import argparse
import time

from pacman.headless import run_headless_game


def main() -> None:
    parser = argparse.ArgumentParser(description="Headless Benchmark for Pac-Man Autonomous Agents")
    parser.add_argument("--map", type=str, default="maps/classic.txt", help="Map file path")
    parser.add_argument("--agent", type=str, default="all", choices=["reflex", "minimax", "alphabeta", "all"])
    parser.add_argument("--depth", type=int, default=2, help="Search depth for Minimax/AlphaBeta")
    parser.add_argument("--radius", type=int, default=8, help="Sensing radius")
    parser.add_argument("--games", type=int, default=3, help="Number of games per agent")
    args = parser.parse_args()

    agents_to_test = ["reflex", "minimax", "alphabeta"] if args.agent == "all" else [args.agent]

    print("=" * 65)
    print(f"PAC-MAN AI HEADLESS BENCHMARK (Map: {args.map}, Depth: {args.depth}, Radius: {args.radius})")
    print("=" * 65)

    for ag in agents_to_test:
        wins = 0
        scores = []
        times = []
        nodes = []

        print(f"\nRunning {args.games} games for agent: [{ag.upper()}] ...")
        t_start = time.perf_counter()

        for g in range(args.games):
            res = run_headless_game(args.map, ag, args.depth, args.radius)
            if res["won"]:
                wins += 1
            scores.append(res["score"])
            times.append(res["avg_time_ms"])
            nodes.append(res["avg_expanded"])
            print(f"  Game {g+1}/{args.games}: Won={res['won']} | Score={res['score']} | Avg Nodes={res['avg_expanded']:.1f} | Avg Time={res['avg_time_ms']:.2f}ms")

        dur = time.perf_counter() - t_start
        win_rate = (wins / args.games) * 100.0
        avg_score = sum(scores) / len(scores)
        avg_nodes = sum(nodes) / len(nodes)
        avg_time_ms = sum(times) / len(times)

        print("-" * 65)
        print(f"SUMMARY [{ag.upper()}]: Win Rate={win_rate:.1f}% | Avg Score={avg_score:.1f} | Avg Nodes/Dec={avg_nodes:.1f} | Avg Time/Dec={avg_time_ms:.2f}ms | Elapsed={dur:.2f}s")
        print("-" * 65)


if __name__ == "__main__":
    main()