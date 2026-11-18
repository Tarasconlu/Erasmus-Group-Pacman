"""Depth-First Search (DFS) pathfinder.

Uninformed search exploring as deep as possible before backtracking.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from typing import TYPE_CHECKING, Optional
from pacman.search.pathfinder import PathFinder
from pacman.search.bfs import get_closest_walkable

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


class DFSPathFinder(PathFinder):
    """Depth-First Search pathfinder."""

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

        # LIFO stack storing (current_tile, path_so_far)
        stack: list[tuple[Tile, list[Tile]]] = [(start, [])]
        visited: set[Tile] = set()
        expanded_nodes = 0

        while stack:
            curr, path = stack.pop()

            if curr in visited:
                continue
            visited.add(curr)
            expanded_nodes += 1

            if curr == valid_goal and path:
                return (path, expanded_nodes)

            # Get neighbors in strict order: UP, LEFT, DOWN, RIGHT
            neighbors = maze.neighbours(curr, agent=agent)

            # Apply banned tile rule on first step only
            if curr == start and banned is not None:
                filtered = [n for n in neighbors if n != banned]
                if filtered:
                    neighbors = filtered

            # To pop neighbors in UP, LEFT, DOWN, RIGHT order,
            # we push them onto the stack in reverse: RIGHT, DOWN, LEFT, UP
            for nbr in reversed(neighbors):
                if nbr not in visited:
                    stack.append((nbr, path + [nbr]))

        return ([], expanded_nodes)
