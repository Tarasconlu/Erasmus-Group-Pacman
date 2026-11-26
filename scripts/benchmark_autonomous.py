"""Headless benchmark script for Pac-Man autonomous agents (Sprint 3).

Runs games without Pygame rendering, comparing Reflex, Minimax, and AlphaBeta
across different search depths and sensing radii.
"""
from __future__ import annotations

import argparse
import sys
import time
from typing import TYPE_CHECKING

from pacman import config
from pacman.agents import AlphaBetaAgent, MinimaxAgent, ReflexAgent
from pacman.model.game_state import GameState
from pacman.model.maze import Maze

if TYPE_CHECKING:
    from pacman.agents.base import PacManController


def run_single_game(
    map_file: str,
    agent_type: str,
    depth: int,
    radius: int,
    seed: int,
    max_steps: int = 10000,
) -> dict:
    """Run a single headless simulation step-by-step."""
    maze = Maze.load(map_file)
    state = GameState(maze)
    state.start_game()

    if agent_type == "minimax":
        agent: PacManController = MinimaxAgent(depth=depth)
    elif agent_type == "alphabeta":
        agent = AlphaBetaAgent(depth=depth)
    else:
        agent = ReflexAgent()

    dt = 1.0 / config.FPS  # 60 FPS simulated delta-time
    total_expanded = 0
    total_time_ms = 0.0
    decisions = 0
    last_tile = None

    step = 0
    while not state.is_won and not state.is_lost and step < max_steps:
        # Check 180s autonomous timeout rule
        if state.clock >= config.AUTONOMOUS_TIMEOUT:
            state.is_lost = True
            break

        pac_tile = state.pacman.tile
        # Trigger decision when Pac-Man enters a new tile center
        if pac_tile != last_tile:
            obs = state.observe(radius)
            action = agent.get_action(obs)
            last_tile = pac_tile
            decisions += 1

            exp = getattr(agent, "last_expanded", 0)
            dec_t = getattr(agent, "last_decision_time_ms", 0.0)
            total_expanded += exp
            total_time_ms += dec_t

            if action in ("UP", "DOWN", "LEFT", "RIGHT"):
                state.pacman.set_desired_direction(action)

        state.update(dt)
        step += 1

    avg_exp = total_expanded / decisions if decisions > 0 else 0.0
    avg_time = total_time_ms / decisions if decisions > 0 else 0.0

    return {
        "won": state.is_won,
        "score": state.score,
        "clock": state.clock,
        "decisions": decisions,
        "avg_expanded": avg_exp,
        "avg_time_ms": avg_time,
    }


def main():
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
            res = run_single_game(args.map, ag, args.depth, args.radius, seed=g)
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