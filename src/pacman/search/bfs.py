"""Breadth-First Search (BFS) pathfinder.

Guaranteed to find an optimal (shortest) path on an unweighted grid.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from collections import deque
from typing import TYPE_CHECKING, Optional
from pacman.search.pathfinder import PathFinder

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


def get_closest_walkable(maze: Maze, target: Tile, agent: int = 1) -> Tile:
    """Find the nearest walkable tile to target, clamping to maze bounds and using BFS."""
    # 1. Clamp target coordinates within maze boundary
    cx = max(0, min(maze.width - 1, target[0]))
    cy = max(0, min(maze.height - 1, target[1]))
    clamped = (cx, cy)

    if maze.is_walkable(clamped, agent=agent):
        return clamped

    # 2. BFS outward from clamped coordinate inside grid bounds
    visited: set[Tile] = {clamped}
    queue: deque[Tile] = deque([clamped])

    while queue:
        curr = queue.popleft()
        if maze.is_walkable(curr, agent=agent):
            return curr

        for _, (dx, dy) in maze.DIRECTIONS:
            nbr = (curr[0] + dx, curr[1] + dy)
            if maze.is_in_bounds(nbr) and nbr not in visited:
                visited.add(nbr)
                queue.append(nbr)

    return maze.pacman_start


class BFSPathFinder(PathFinder):
    """Breadth-First Search pathfinder returning the shortest path."""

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

        # BFS queue stores current tile
        queue: deque[Tile] = deque([start])
        parent: dict[Tile, Optional[Tile]] = {start: None}
        expanded_nodes = 0

        while queue:
            curr = queue.popleft()
            expanded_nodes += 1

            # Get neighbors in strict order: UP, LEFT, DOWN, RIGHT
            neighbors = maze.neighbours(curr, agent=agent)

            # Apply banned tile rule on first step only (unless it's the only way out)
            if curr == start and banned is not None:
                filtered = [n for n in neighbors if n != banned]
                if filtered:
                    neighbors = filtered

            for nbr in neighbors:
                if nbr not in parent:
                    parent[nbr] = curr
                    if nbr == valid_goal:
                        # Reconstruct path
                        path: list[Tile] = []
                        step_node: Optional[Tile] = valid_goal
                        while step_node is not None and step_node != start:
                            path.append(step_node)
                            step_node = parent[step_node]
                        path.reverse()
                        return (path, expanded_nodes)

                    queue.append(nbr)

        return ([], expanded_nodes)
