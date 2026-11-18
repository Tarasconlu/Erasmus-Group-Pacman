"""Greedy Best-First Search pathfinder.

Informed search guided purely by heuristic distance h(n) without considering path cost g(n).
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
import heapq
from typing import TYPE_CHECKING, Optional
from pacman.search.pathfinder import PathFinder
from pacman.search.bfs import get_closest_walkable
from pacman.search.astar import manhattan_distance

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


class GreedyBestFirstPathFinder(PathFinder):
    """Greedy Best-First Search using only Manhattan distance heuristic."""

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

        entry_counter = 0
        h_start = manhattan_distance(start, valid_goal)
        pq: list[tuple[int, int, Tile, list[Tile]]] = [(h_start, entry_counter, start, [])]

        visited: set[Tile] = {start}
        expanded_nodes = 0

        while pq:
            _, _, curr, path = heapq.heappop(pq)
            expanded_nodes += 1

            if curr == valid_goal and path:
                return (path, expanded_nodes)

            neighbors = maze.neighbours(curr, agent=agent)

            # Apply banned tile rule on first step only
            if curr == start and banned is not None:
                filtered = [n for n in neighbors if n != banned]
                if filtered:
                    neighbors = filtered

            for nbr in neighbors:
                if nbr not in visited:
                    visited.add(nbr)
                    entry_counter += 1
                    h_val = manhattan_distance(nbr, valid_goal)
                    heapq.heappush(pq, (h_val, entry_counter, nbr, path + [nbr]))

        return ([], expanded_nodes)
