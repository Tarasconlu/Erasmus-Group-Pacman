"""Pac-Man model entity.

Represents Pac-Man's state, position, movement, and animation progression.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from typing import TYPE_CHECKING
from pacman import config

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile

# Direction vectors: (dx, dy)
DIRECTIONS: dict[str, tuple[int, int]] = {
    "UP": (0, -1),
    "LEFT": (-1, 0),
    "DOWN": (0, 1),
    "RIGHT": (1, 0),
    "NONE": (0, 0),
}

# Reverse direction lookup
OPPOSITE_DIRECTIONS: dict[str, str] = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
    "NONE": "NONE",
}


class PacMan:
    """Pac-Man player character logic and continuous movement."""

    def __init__(self, start_tile: Tile, speed: float = config.PACMAN_SPEED):
        self.start_tile = start_tile
        self.speed = speed  # tiles per second

        # Continuous position in tile coordinates (x, y)
        self.x: float = float(start_tile[0])
        self.y: float = float(start_tile[1])

        # Grid tile position
        self.tile: Tile = start_tile

        # Movement directions
        self.direction: str = "NONE"
        self.desired_direction: str = "NONE"

        # Animation (frame counter for mouth opening: 0: closed, 1: semi-open, 2: wide open)
        self.anim_frame: float = 0.0
        self.anim_speed: float = 10.0  # frames per second

    def reset(self) -> None:
        """Reset Pac-Man to the starting tile."""
        self.x = float(self.start_tile[0])
        self.y = float(self.start_tile[1])
        self.tile = self.start_tile
        self.direction = "NONE"
        self.desired_direction = "NONE"
        self.anim_frame = 0.0

    def set_desired_direction(self, new_dir: str) -> None:
        """Buffer a requested direction from player input."""
        if new_dir in DIRECTIONS:
            self.desired_direction = new_dir

    def update(self, dt: float, maze: Maze) -> None:
        """Advance Pac-Man's position and animation smoothly over dt seconds."""
        # 1. Immediate reversal: if player requests opposite direction, turn at once
        if self.desired_direction != "NONE" and self.desired_direction == OPPOSITE_DIRECTIONS.get(self.direction):
            self.direction = self.desired_direction
            self.desired_direction = "NONE"

        # Current tile center
        curr_tile_x = round(self.x)
        curr_tile_y = round(self.y)
        self.tile = (curr_tile_x, curr_tile_y)

        # Distance to center of the tile
        dist_to_center_x = self.x - curr_tile_x
        dist_to_center_y = self.y - curr_tile_y

        # Distance to travel this frame
        step = self.speed * dt

        # 2. Try to turn to desired_direction if near center of current tile
        tolerance = max(0.1, step * 1.5)
        if self.desired_direction != "NONE" and self.desired_direction != self.direction:
            # Check if near tile center perpendicular to desired movement
            ddx, ddy = DIRECTIONS[self.desired_direction]
            can_turn = False
            target_tile = (curr_tile_x + ddx, curr_tile_y + ddy)

            # Warp tunnel check for turning target
            if (curr_tile_x, curr_tile_y) in maze.warp_tunnels:
                if target_tile[0] < 0:
                    target_tile = maze.warp_tunnels[(curr_tile_x, curr_tile_y)]
                elif target_tile[0] >= maze.width:
                    target_tile = maze.warp_tunnels[(curr_tile_x, curr_tile_y)]

            if maze.is_walkable(target_tile, agent=0):
                # When turning horizontally, we must be close to the tile's y-center
                if ddx != 0 and abs(dist_to_center_y) <= tolerance:
                    self.y = float(curr_tile_y)
                    self.direction = self.desired_direction
                    self.desired_direction = "NONE"
                # When turning vertically, we must be close to the tile's x-center
                elif ddy != 0 and abs(dist_to_center_x) <= tolerance:
                    self.x = float(curr_tile_x)
                    self.direction = self.desired_direction
                    self.desired_direction = "NONE"

        # 3. Move along current direction
        if self.direction != "NONE":
            dx, dy = DIRECTIONS[self.direction]
            next_tile = (curr_tile_x + dx, curr_tile_y + dy)

            # Check warp tunnel transition
            is_in_tunnel = (curr_tile_x, curr_tile_y) in maze.warp_tunnels

            if not maze.is_walkable(next_tile, agent=0) and not is_in_tunnel:
                # Wall ahead: move towards center, but do not overshoot
                if dx > 0 and self.x + step >= curr_tile_x:
                    self.x = float(curr_tile_x)
                    self.direction = "NONE"
                elif dx < 0 and self.x - step <= curr_tile_x:
                    self.x = float(curr_tile_x)
                    self.direction = "NONE"
                elif dy > 0 and self.y + step >= curr_tile_y:
                    self.y = float(curr_tile_y)
                    self.direction = "NONE"
                elif dy < 0 and self.y - step <= curr_tile_y:
                    self.y = float(curr_tile_y)
                    self.direction = "NONE"
                else:
                    self.x += dx * step
                    self.y += dy * step
            else:
                self.x += dx * step
                self.y += dy * step

            # Advance mouth animation only while moving
            if self.direction != "NONE":
                self.anim_frame = (self.anim_frame + self.anim_speed * dt) % 4.0

        # 4. Handle Warp Tunnel wrapping
        if self.x < -0.5:
            self.x = float(maze.width) - 0.5
        elif self.x > maze.width - 0.5:
            self.x = -0.5

        # Re-update current tile
        self.tile = (round(self.x) % maze.width, round(self.y))
