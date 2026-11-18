"""PathFinder abstract base class / interface.

CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile


class PathFinder(ABC):
    """Abstract interface for all pathfinding algorithms."""

    @abstractmethod
    def find_path(
        self,
        maze: Maze,
        start: Tile,
        goal: Tile,
        banned: Optional[Tile] = None,
        agent: int = 1,
    ) -> tuple[list[Tile], int]:
        """Find a path from start to goal.

        Parameters
        ----------
        maze : Maze
            The maze spatial grid.
        start : Tile
            The starting tile (x, y).
        goal : Tile
            The target tile (x, y).
        banned : Tile, optional
            The tile immediately behind the character, which the first step
            may not take unless no other path exists.
        agent : int
            Agent identifier (0 for Pac-Man, 1..4 for ghosts).

        Returns
        -------
        tuple[list[Tile], int]
            A tuple containing:
            - list[Tile]: Sequence of tiles from start to goal (excluding start).
            - int: The count of nodes expanded during the search.
        """
        pass
