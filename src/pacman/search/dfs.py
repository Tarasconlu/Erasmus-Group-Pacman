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

        # LIFO stack storing current tile
        stack: list[Tile] = [start]
        parent: dict[Tile, Optional[Tile]] = {start: None}
        expanded_nodes = 0

        while stack:
            curr = stack.pop()
            expanded_nodes += 1

            if curr == valid_goal and curr != start:
                path: list[Tile] = []
                step_node: Optional[Tile] = valid_goal
                while step_node is not None and step_node != start:
                    path.append(step_node)
                    step_node = parent[step_node]
                path.reverse()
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
                if nbr not in parent:
                    parent[nbr] = curr
                    # Early goal detection
                    if nbr == valid_goal:
                        path: list[Tile] = []
                        step_node = valid_goal
                        while step_node is not None and step_node != start:
                            path.append(step_node)
                            step_node = parent[step_node]
                        path.reverse()
                        return (path, expanded_nodes)

                    stack.append(nbr)

        return ([], expanded_nodes)
