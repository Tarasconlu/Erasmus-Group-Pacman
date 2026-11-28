"""Headless simulation runner for autonomous Pac-Man agents.

Provides a Pygame-free simulation loop shared by the CLI (--headless)
and benchmark scripts.
"""
from __future__ import annotations

import math
from typing import TYPE_CHECKING

from pacman import config
from pacman.agents import AlphaBetaAgent, MinimaxAgent, ReflexAgent
from pacman.model.game_state import GameState
from pacman.model.maze import Maze
from pacman.search import (
    AStarPathFinder,
    BFSPathFinder,
    DFSPathFinder,
    GreedyBestFirstPathFinder,
)

if TYPE_CHECKING:
    from pacman.agents.base import PacManController
    from pacman.search.pathfinder import PathFinder


def create_agent(agent_name: str, depth: int = config.DEFAULT_SEARCH_DEPTH) -> tuple[str, PacManController]:
    """Instantiate an autonomous Pac-Man controller from its key name."""
    norm = (agent_name or "reflex").strip().lower()
    clamped_depth = max(1, min(4, int(depth)))
    if norm == "minimax":
        return ("Minimax", MinimaxAgent(depth=clamped_depth))
    if norm in ("alphabeta", "alpha-beta", "alpha_beta", "ab"):
        return ("AlphaBeta", AlphaBetaAgent(depth=clamped_depth))
    return ("Reflex", ReflexAgent())


def create_ghost_pathfinder(ghost_algo: str | None) -> PathFinder | None:
    """Instantiate a ghost PathFinder from a CLI algorithm name."""
    if not ghost_algo:
        return None
    algo_map: dict[str, type[PathFinder]] = {
        "astar": AStarPathFinder,
        "a*": AStarPathFinder,
        "bfs": BFSPathFinder,
        "dfs": DFSPathFinder,
        "greedy": GreedyBestFirstPathFinder,
    }
    cls = algo_map.get(ghost_algo.strip().lower())
    return cls() if cls is not None else None


def is_pacman_near_tile_center(state: GameState, threshold: float = 0.18) -> bool:
    """Return True when Pac-Man is close enough to its current tile center."""
    pac = state.pacman
    tx, ty = float(pac.tile[0]), float(pac.tile[1])
    return math.hypot(pac.x - tx, pac.y - ty) <= threshold


def run_headless_game(
    map_file: str,
    agent_type: str = "reflex",
    depth: int = config.DEFAULT_SEARCH_DEPTH,
    radius: int = config.DEFAULT_SENSING_RADIUS,
    ghost_algo: str | None = None,
    max_steps: int = 10000,
) -> dict[str, float | int | bool]:
    """Run a single headless simulation step-by-step and return telemetry."""
    maze = Maze.load(map_file)
    pathfinder = create_ghost_pathfinder(ghost_algo)
    state = GameState(maze, pathfinder=pathfinder)
    state.start_game()

    _, agent = create_agent(agent_type, depth=depth)
    sensing_radius = max(1, int(radius))

    dt = 1.0 / config.FPS
    total_expanded = 0
    total_time_ms = 0.0
    decisions = 0
    last_tile: tuple[int, int] | None = None

    step = 0
    while not state.is_won and not state.is_lost and step < max_steps:
        if state.clock >= config.AUTONOMOUS_TIMEOUT:
            state.is_lost = True
            break

        pac_tile = state.pacman.tile
        if (pac_tile != last_tile or state.pacman.direction == "NONE") and is_pacman_near_tile_center(state):
            obs = state.observe(sensing_radius)
            action = agent.get_action(obs)
            last_tile = pac_tile
            decisions += 1

            total_expanded += getattr(agent, "last_expanded", 0)
            total_time_ms += getattr(agent, "last_decision_time_ms", 0.0)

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
