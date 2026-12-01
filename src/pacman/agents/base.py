from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque
from typing import TYPE_CHECKING

from pacman import config
from pacman.model.pacman import DIRECTIONS, OPPOSITE_DIRECTIONS

if TYPE_CHECKING:
    from pacman.model.game_state import GameState


class PacManController(ABC):
    """Interface for any Pac-Man controller (manual or AI)."""

    name: str = "Controller"

    def __init__(self) -> None:
        self.last_expanded: int = 0
        self.last_decision_time_ms: float = 0.0
        self.last_evaluation: float = 0.0
        self._recent_tiles: deque[tuple[int, int]] = deque(maxlen=config.AI_RECENT_TILE_WINDOW)
        self._last_food_count: int | None = None
        self._last_lives: int | None = None
        self._last_recorded_tile: tuple[int, int] | None = None

    def _reset_decision_telemetry(self) -> None:
        """Reset per-decision search telemetry without clearing oscillation memory."""
        self.last_expanded = 0
        self.last_decision_time_ms = 0.0
        self.last_evaluation = 0.0

    def reset_stats(self) -> None:
        """Reset per-decision telemetry counters and oscillation memory."""
        self._reset_decision_telemetry()
        self._recent_tiles.clear()
        self._last_food_count = None
        self._last_lives = None
        self._last_recorded_tile = None

    def _prepare_anti_pingpong(self, state: GameState) -> None:
        """Reset oscillation memory whenever food is eaten, lives change, or Pac-Man respawns."""
        food_count = len(state.dots) + len(state.energizers)
        lives = getattr(state, "lives", 0)
        pac_tile = state.pacman.tile

        teleported = False
        if self._last_recorded_tile is not None:
            lx, ly = self._last_recorded_tile
            dx = abs(pac_tile[0] - lx)
            dy = abs(pac_tile[1] - ly)
            if dx + dy > 2 and pac_tile not in state.maze.warp_tunnels:
                teleported = True

        if (
            self._last_food_count is None
            or food_count != self._last_food_count
            or self._last_lives != lives
            or teleported
        ):
            self._recent_tiles.clear()
            self._last_recorded_tile = None

        self._last_food_count = food_count
        self._last_lives = lives

    def _root_action_adjustment(self, state: GameState, action: str) -> float:
        """Compute small anti-reversal and anti-revisit penalties for root action selection."""
        if action == "STOP":
            return 0.0

        adj = 0.0
        curr_dir = state.pacman.direction
        if curr_dir in ("UP", "DOWN", "LEFT", "RIGHT") and action == OPPOSITE_DIRECTIONS.get(curr_dir):
            adj -= config.AI_REVERSAL_PENALTY

        if self._recent_tiles:
            dx, dy = DIRECTIONS.get(action, (0, 0))
            next_tile = state._step_tile(state.pacman.tile, dx, dy)
            visits = self._recent_tiles.count(next_tile)
            if visits > 0:
                adj -= config.AI_REVISIT_PENALTY * visits

        return adj

    def _record_decision(self, state: GameState) -> None:
        """Record the tile from which Pac-Man just made a decision."""
        pac_tile = state.pacman.tile
        if pac_tile != self._last_recorded_tile:
            self._recent_tiles.append(pac_tile)
            self._last_recorded_tile = pac_tile

    @abstractmethod
    def get_action(self, state: GameState) -> str:
        """Choose an action ('UP', 'LEFT', 'DOWN', 'RIGHT', or 'STOP') for Pac-Man."""


class SearchAgent(PacManController, ABC):
    """Base class for autonomous search-based Pac-Man agents."""

    def __init__(self, depth: int = 2) -> None:
        super().__init__()
        self.depth: int = max(1, int(depth))