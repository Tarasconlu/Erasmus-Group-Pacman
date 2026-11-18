"""Ghost personality strategy objects.

Computes the chase target tile for each ghost according to Section 3.4 and Table 5.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
import math
from typing import TYPE_CHECKING
from pacman import config
from pacman.model.pacman import DIRECTIONS

if TYPE_CHECKING:
    from pacman.model.game_state import GameState
    from pacman.model.ghost import Ghost
    from pacman.model.maze import Tile


class Personality(ABC):
    """Abstract strategy interface for ghost target calculation."""

    @abstractmethod
    def target(self, state: GameState, ghost: Ghost) -> Tile:
        """Compute the chase target tile for the ghost."""
        pass


class BlinkyPersonality(Personality):
    """Blinky (Shadow - Red): Directly pursues Pac-Man's current tile."""

    def target(self, state: GameState, ghost: Ghost) -> Tile:
        return state.pacman.tile


class PinkyPersonality(Personality):
    """Pinky (Speedy - Pink): Targets 4 tiles ahead of Pac-Man in his current direction."""

    def target(self, state: GameState, ghost: Ghost) -> Tile:
        pac_tile = state.pacman.tile
        p_dir = state.pacman.direction
        dx, dy = DIRECTIONS.get(p_dir, (0, 0))
        return (pac_tile[0] + config.PINKY_LOOK_AHEAD * dx, pac_tile[1] + config.PINKY_LOOK_AHEAD * dy)


class InkyPersonality(Personality):
    """Inky (Bashful - Cyan): Computes pivot 2 tiles ahead of Pac-Man, doubles vector from Blinky."""

    def target(self, state: GameState, ghost: Ghost) -> Tile:
        pac_tile = state.pacman.tile
        p_dir = state.pacman.direction
        dx, dy = DIRECTIONS.get(p_dir, (0, 0))

        # Pivot is 2 tiles ahead of Pac-Man
        pivot = (pac_tile[0] + config.INKY_LOOK_AHEAD * dx, pac_tile[1] + config.INKY_LOOK_AHEAD * dy)

        # Locate Blinky (ghost_id == 1 or name == "Blinky")
        blinky = next((g for g in state.ghosts if g.ghost_id == 1 or g.name == "Blinky"), None)
        blinky_tile = blinky.tile if blinky else ghost.tile

        # Vector from Blinky to pivot, doubled
        vec_x = pivot[0] - blinky_tile[0]
        vec_y = pivot[1] - blinky_tile[1]

        return (blinky_tile[0] + 2 * vec_x, blinky_tile[1] + 2 * vec_y)


class ClydePersonality(Personality):
    """Clyde (Pokey - Orange): Targets Pac-Man if distance >= 8, else flees to bottom-left corner."""

    def target(self, state: GameState, ghost: Ghost) -> Tile:
        pac_tile = state.pacman.tile
        gx, gy = ghost.tile
        dist = math.hypot(gx - pac_tile[0], gy - pac_tile[1])

        if dist >= config.CLYDE_SHYNESS_RADIUS:
            return pac_tile
        else:
            return ghost.scatter_corner
