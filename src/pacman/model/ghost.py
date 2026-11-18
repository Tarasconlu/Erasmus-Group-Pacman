"""Ghost model entity and state enumeration.

Represents ghost state, position, movement, and life cycle.
CRITICAL: Never import pygame in this module.
"""
from __future__ import annotations
from enum import Enum, auto
from typing import TYPE_CHECKING, Optional
from pacman import config

if TYPE_CHECKING:
    from pacman.model.maze import Maze, Tile
    from pacman.model.personalities import Personality

# Movement directions
DIRECTIONS: dict[str, tuple[int, int]] = {
    "UP": (0, -1),
    "LEFT": (-1, 0),
    "DOWN": (0, 1),
    "RIGHT": (1, 0),
    "NONE": (0, 0),
}

OPPOSITE_DIRECTIONS: dict[str, str] = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT",
    "NONE": "NONE",
}


class GhostState(Enum):
    """The five operational states of a ghost (Figure 8 & Figure 9)."""
    IN_HOUSE = auto()
    SCATTER = auto()
    CHASE = auto()
    FRIGHTENED = auto()
    EATEN = auto()


class Ghost:
    """A ghost entity with autonomous movement, state transitions, and path navigation."""

    def __init__(
        self,
        ghost_id: int,
        name: str,
        start_tile: Tile,
        scatter_corner: Tile,
        release_dots: int,
        personality: Personality,
    ):
        self.ghost_id = ghost_id
        self.name = name
        self.start_tile = start_tile
        self.scatter_corner = scatter_corner
        self.release_dots = release_dots
        self.personality = personality

        # Continuous coordinates
        self.x: float = float(start_tile[0])
        self.y: float = float(start_tile[1])
        self.tile: Tile = start_tile

        # Direction
        self.direction: str = "NONE"

        # State machine
        if ghost_id == 1:
            self.state: GhostState = GhostState.SCATTER
            self.direction = "LEFT"
        else:
            self.state = GhostState.IN_HOUSE
            self.direction = "UP"

        # Pathfinding and targets
        self.target_tile: Tile = scatter_corner
        self.next_tile: Optional[Tile] = None
        self.path: list[Tile] = []
        self.last_expanded_nodes: int = 0
        self.last_search_time_ms: float = 0.0
        self.house_timer: float = 0.0

    @property
    def speed(self) -> float:
        """Dynamic speed depending on state."""
        if self.state == GhostState.EATEN:
            return config.GHOST_NORMAL_SPEED * 2.0  # Eyes move fast back to house
        if self.state == GhostState.FRIGHTENED:
            return config.GHOST_NORMAL_SPEED * config.GHOST_FRIGHTENED_SPEED_MULTIPLIER
        return config.GHOST_NORMAL_SPEED

    def reset(self) -> None:
        """Reset ghost to initial spawn position and default state."""
        self.x = float(self.start_tile[0])
        self.y = float(self.start_tile[1])
        self.tile = self.start_tile
        self.next_tile = None
        self.path = []
        self.target_tile = self.scatter_corner
        self.last_expanded_nodes = 0
        self.house_timer = 0.0

        if self.ghost_id == 1:
            self.state = GhostState.SCATTER
            self.direction = "LEFT"
        else:
            self.state = GhostState.IN_HOUSE
            self.direction = "UP"

    def reverse(self) -> None:
        """Instantly reverse direction (forced reversal on state changes)."""
        rev = OPPOSITE_DIRECTIONS.get(self.direction, "NONE")
        if rev != "NONE":
            self.direction = rev
            self.next_tile = None
            self.path = []

    def can_leave_house(self, dots_eaten: int, is_post_death: bool = False, dots_since_death: int = 0) -> bool:
        """Check if this ghost has met its release criteria to exit the house."""
        if self.state != GhostState.IN_HOUSE:
            return False

        if not is_post_death:
            # Initial game start: use standard dot release limits (0, 30, 60)
            return dots_eaten >= self.release_dots

        # Post-death respawn: staggered timer or dots since respawn (Arcade rules)
        delay = config.POST_DEATH_RELEASE_DELAYS.get(self.ghost_id, 0.0)
        req_dots = config.POST_DEATH_RELEASE_DOTS.get(self.ghost_id, 0)
        return self.house_timer >= delay or dots_since_death >= req_dots
