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
    """Find the nearest walkable tile to target if target is inside a wall or invalid."""
    if maze.is_in_bounds(target) and maze.is_walkable(target, agent=agent):
        return target

    # BFS outward from target to find closest walkable tile
    visited: set[Tile] = {target}
    queue: deque[Tile] = deque([target])

    while queue:
        curr = queue.popleft()
        if maze.is_in_bounds(curr) and maze.is_walkable(curr, agent=agent):
            return curr

        for _, (dx, dy) in maze.DIRECTIONS:
            nbr = (curr[0] + dx, curr[1] + dy)
            if maze.is_in_bounds(nbr) and nbr not in visited:
                visited.add(nbr)
                queue.append(nbr)

    return target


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

        # BFS queue stores (current_tile, path_so_far)
        queue: deque[tuple[Tile, list[Tile]]] = deque([(start, [])])
        visited: set[Tile] = {start}
        expanded_nodes = 0

        while queue:
            curr, path = queue.popleft()
            expanded_nodes += 1

            # Get neighbors in strict order: UP, LEFT, DOWN, RIGHT
            neighbors = maze.neighbours(curr, agent=agent)

            # Apply banned tile rule on first step only (unless it's the only way out)
            if curr == start and banned is not None:
                filtered = [n for n in neighbors if n != banned]
                if filtered:
                    neighbors = filtered

            for nbr in neighbors:
                if nbr == valid_goal:
                    return (path + [nbr], expanded_nodes)

                if nbr not in visited:
                    visited.add(nbr)
                    queue.append((nbr, path + [nbr]))

        return ([], expanded_nodes)
