"""A* Informed Search pathfinder.

Uses Manhattan distance heuristic to guide search toward the goal efficiently.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
import heapq
from typing import TYPE_CHECKING, Optional
from pacman.search.pathfinder import PathFinder
from pacman.search.bfs import get_closest_walkable

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


def manhattan_distance(a: Tile, b: Tile) -> int:
    """Compute Manhattan distance between two grid tiles."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class AStarPathFinder(PathFinder):
    """A* search pathfinder using Manhattan distance heuristic."""

    def find_path(
        self,
        maze: Maze,
        start: Tile,
        goal: Tile,
        banned: Optional[Tile] = None,
        agent: int = 1,
    ) -> tuple[list[Tile], int]:
        valid_goal = get_closest_walkable(maze, goal, agent=agent)

        if start == valid_goal:
            return ([], 0)

        # Priority queue stores tuples: (f_score, tie_breaker, g_cost, current_tile)
        entry_counter = 0
        h_start = manhattan_distance(start, valid_goal)
        pq: list[tuple[int, int, int, Tile]] = [(h_start, entry_counter, 0, start)]

        # Best g-cost found so far and parent pointers for path reconstruction
        best_g: dict[Tile, int] = {start: 0}
        parent: dict[Tile, Optional[Tile]] = {start: None}
        expanded_nodes = 0

        while pq:
            f_score, _, g_cost, curr = heapq.heappop(pq)

            if curr == valid_goal and curr != start:
                path: list[Tile] = []
                step_node: Optional[Tile] = valid_goal
                while step_node is not None and step_node != start:
                    path.append(step_node)
                    step_node = parent[step_node]
                path.reverse()
                return (path, expanded_nodes)

            if g_cost > best_g.get(curr, float("inf")):
                continue

            expanded_nodes += 1

            # Get neighbors in strict order: UP, LEFT, DOWN, RIGHT
            neighbors = maze.neighbours(curr, agent=agent)

            # Apply banned tile rule on first step only
            if curr == start and banned is not None:
                filtered = [n for n in neighbors if n != banned]
                if filtered:
                    neighbors = filtered

            for nbr in neighbors:
                new_g = g_cost + 1
                if new_g < best_g.get(nbr, float("inf")):
                    best_g[nbr] = new_g
                    parent[nbr] = curr
                    h_val = manhattan_distance(nbr, valid_goal)
                    f_val = new_g + h_val
                    entry_counter += 1
                    # Since neighbors are processed in UP, LEFT, DOWN, RIGHT order,
                    # entry_counter ensures identical f_scores break ties in that exact order
                    heapq.heappush(pq, (f_val, entry_counter, new_g, nbr))

        return ([], expanded_nodes)
